"""Resilient public GitHub REST and GraphQL client using Python stdlib."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "dandisetiawanco-profile-engine/2.0"


def _request_with_retry(
    url: str,
    headers: dict[str, str],
    payload: bytes | None = None,
    retries: int = 3,
    timeout: int = 20,
) -> bytes:
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=payload, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            last_err = err
            if err.code in (403, 429):
                remaining = err.headers.get("X-RateLimit-Remaining", "")
                retry_after = err.headers.get("Retry-After", "")
                if remaining == "0" and not retry_after:
                    raise RuntimeError(f"GitHub API rate limit exhausted ({err.code}) for {url}") from err
                wait_s = min(int(retry_after) if retry_after.isdigit() else (2 ** attempt), 10)
                time.sleep(wait_s)
                continue
            if err.code >= 500 and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as err:
            last_err = err
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f"Request failed after {retries} attempts: {last_err}")


def api_get_json(url: str, token: str) -> Any:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    raw = _request_with_retry(url, headers=headers)
    return json.loads(raw.decode("utf-8"))


def api_graphql(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    if not token:
        raise ValueError("GITHUB_TOKEN is required for a live refresh")
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    raw = _request_with_retry("https://api.github.com/graphql", headers=headers, payload=body)
    data = json.loads(raw.decode("utf-8"))
    if data.get("errors"):
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data


KINDS = ("commit", "issue", "pullRequest", "pullRequestReview")


def activity(owner, token, end):
    # Never use the authenticated calendar: it can include private activity.
    fields = "".join(kind + """ContributionsByRepository(maxRepositories:100){
      repository {nameWithOwner isPrivate}
      contributions(first:100){pageInfo{hasNextPage} nodes{occurredAt """ +
                     ("commitCount" if kind == "commit" else "") + "}}}" for kind in KINDS)
    query = """query($login:String!,$from:DateTime!,$to:DateTime!){
      user(login:$login){contributionsCollection(from:$from,to:$to){""" + fields + "}}}"
    start = end - dt.timedelta(days=363)
    result = api_graphql(query, dict(login=owner, **{
        "from": f"{start}T00:00:00Z", "to": f"{end}T23:59:59Z"}), token)
    collection = result["data"]["user"]["contributionsCollection"]
    days = [0] * 364
    commits = {}
    for kind in KINDS:
        groups = collection[kind + "ContributionsByRepository"]
        if len(groups) >= 100:
            raise ValueError("Repository contribution limit reached")
        for group in groups:
            repo = group["repository"]
            if type(repo["isPrivate"]) is not bool:
                raise ValueError("Missing repository visibility")
            if repo["isPrivate"]:
                continue
            rows = group["contributions"]
            if rows["pageInfo"]["hasNextPage"]:
                raise ValueError("Contribution page incomplete")
            for row in rows["nodes"]:
                date = dt.datetime.fromisoformat(row["occurredAt"].replace("Z", "+00:00"))
                i = (date.astimezone(dt.timezone.utc).date() - start).days
                if not 0 <= i < len(days):
                    raise ValueError("Unexpected contribution date")
                count = row["commitCount"] if kind == "commit" else 1
                days[i] += count
                if kind == "commit":
                    name = repo["nameWithOwner"]
                    commits[name] = commits.get(name, 0) + count
    return dict(start=str(start), end=str(end), commits=commits,
                days=days, active_days=sum(bool(n) for n in days),
                weeks=[sum(days[i:i+7]) for i in range(0, 364, 7)])


def fetch_profile_dataset(config):
    token = os.environ.get("GITHUB_TOKEN", "")
    owner = config["username"]
    now = dt.datetime.now(dt.timezone.utc)
    data = activity(owner, token, now.date() - dt.timedelta(days=now.weekday()+1))
    base = "https://api.github.com"

    def get(path):
        return api_get_json(base + path, token)

    repos = get(f"/users/{owner}/repos?type=owner&per_page=100")
    if not isinstance(repos, list) or len(repos) != get(f"/users/{owner}")["public_repos"] or len(repos) >= 100:
        raise ValueError("Incomplete public repository list")
    names = sorted(r["name"] for r in repos if r["private"] is False and not r["fork"]
                   and r["owner"]["login"] == owner)
    releases, languages, release_counts = [], {}, {}
    for name in names:
        if not re.fullmatch(r"[\w.-]+", name):
            raise ValueError("Unexpected repository name")
        repo = f"/repos/{owner}/{name}"
        sizes = get(repo + "/languages")
        if not isinstance(sizes, dict) or any(type(n) is not int or n <= 0 for n in sizes.values()):
            raise ValueError(f"Invalid language data for {name}")
        languages[name] = sizes
        if name == owner:
            continue
        release_counts[name] = 0
        for page in range(1, 11):
            items = get(repo + f"/releases?per_page=100&page={page}")
            if not isinstance(items, list):
                raise ValueError("Malformed release feed")
            for item in items:
                if item["draft"] is not False or item["prerelease"] is not False:
                    continue
                dt.datetime.fromisoformat(item["published_at"].replace("Z", "+00:00"))
                release_counts[name] += 1
                releases.append([item["published_at"], name, item["tag_name"], item["html_url"]])
            if len(items) < 100:
                break
        else:
            raise ValueError("Release pagination limit reached")
    return dict(data, repositories=names, languages=languages,
                latest=max(releases), release_counts=release_counts,
                refreshed=now.strftime("%Y-%m-%d %H:%M UTC"))
