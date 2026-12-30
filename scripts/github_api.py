"""Resilient GitHub REST and GraphQL client using Python stdlib.

Fetches paginated owned public repositories, Linguist language bytes, published
stable releases, and rolling 12-month contribution calendar data while never
fetching or storing private repository names, code, or metadata.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "dandisetiawanco-profile-engine/3.0"
MAX_REPO_PAGES = 50
MAX_RELEASE_PAGES = 20
ACTIVE_REPO_DAYS = 90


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


def _parse_utc(stamp: str) -> dt.datetime:
    return dt.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def activity(owner: str, token: str, end: dt.date) -> dict[str, Any]:
    """Fetch rolling 364-day contributionCalendar + public-only commit breakdown.

    GraphQL `contributionCalendar` yields only aggregate daily counts (never
    private repo names or metadata). Repository-level commit counts explicitly
    skip every private repository (`isPrivate: true`).
    """
    query = """query($login:String!,$from:DateTime!,$to:DateTime!){
      user(login:$login){
        publicRepos: repositories(ownerAffiliations:OWNER, privacy:PUBLIC){ totalCount }
        accessibleRepos: repositories(ownerAffiliations:OWNER){ totalCount }
        contributionsCollection(from:$from, to:$to){
          contributionCalendar{
            totalContributions
            weeks{
              contributionDays{
                date
                contributionCount
              }
            }
          }
          commitContributionsByRepository(maxRepositories:100){
            repository{ nameWithOwner isPrivate }
            contributions(first:100){
              pageInfo{ hasNextPage }
              nodes{ occurredAt commitCount }
            }
          }
        }
      }
    }"""
    start = end - dt.timedelta(days=363)
    result = api_graphql(
        query,
        {
            "login": owner,
            "from": f"{start}T00:00:00Z",
            "to": f"{end}T23:59:59Z",
        },
        token,
    )
    user = result["data"]["user"]
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]

    day_map: dict[dt.date, int] = {}
    for week in calendar["weeks"]:
        for entry in week["contributionDays"]:
            d = dt.date.fromisoformat(entry["date"])
            count = entry["contributionCount"]
            if type(count) is not int or count < 0:
                raise ValueError("Invalid contributionCalendar count")
            day_map[d] = count

    days: list[int] = []
    for offset in range(364):
        current = start + dt.timedelta(days=offset)
        if current not in day_map:
            raise ValueError(f"Incomplete contributionCalendar: missing {current}")
        days.append(day_map[current])

    commits: dict[str, int] = {}
    groups = collection["commitContributionsByRepository"]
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
            date = _parse_utc(row["occurredAt"]).date()
            if not start <= date <= end:
                continue
            name = repo["nameWithOwner"]
            commits[name] = commits.get(name, 0) + row["commitCount"]

    gql_public = user["publicRepos"]["totalCount"]
    gql_accessible = user["accessibleRepos"]["totalCount"]
    if type(gql_public) is not int or type(gql_accessible) is not int or gql_accessible < gql_public:
        raise ValueError("Invalid GraphQL repository totals")

    return {
        "start": str(start),
        "end": str(end),
        "days": days,
        "weeks": [sum(days[i : i + 7]) for i in range(0, 364, 7)],
        "total_contributions": sum(days),
        "active_days": sum(1 for n in days if n > 0),
        "commits": commits,
        "graphql_public_repositories": gql_public,
        "total_repositories": gql_accessible,
    }


def fetch_paginated_public_repos(owner: str, token: str, base: str = "https://api.github.com") -> list[dict[str, Any]]:
    """Fetch every page of owned public repositories via REST API."""
    repos: list[dict[str, Any]] = []
    seen: set[str] = set()
    for page in range(1, MAX_REPO_PAGES + 1):
        batch = api_get_json(f"{base}/users/{owner}/repos?type=owner&per_page=100&page={page}", token)
        if not isinstance(batch, list):
            raise ValueError("Malformed repository list response")
        for item in batch:
            name = item.get("name")
            if not isinstance(name, str) or name in seen:
                continue
            seen.add(name)
            repos.append(item)
        if len(batch) < 100:
            break
    else:
        raise ValueError("Repository pagination limit reached")
    return repos


def fetch_profile_dataset(config: dict[str, Any]) -> dict[str, Any]:
    token = os.environ.get("GITHUB_TOKEN", "")
    owner = config["username"]
    now = dt.datetime.now(dt.timezone.utc)
    cutoff_90d = now - dt.timedelta(days=ACTIVE_REPO_DAYS)

    cal = activity(owner, token, now.date())
    base = "https://api.github.com"

    def get(path: str) -> Any:
        return api_get_json(base + path, token)

    user_info = get(f"/users/{owner}")
    expected_public = user_info.get("public_repos")
    if type(expected_public) is not int or expected_public < 0:
        raise ValueError("Invalid public_repos count from user endpoint")

    raw_repos = fetch_paginated_public_repos(owner, token, base=base)
    owned_public = [
        r for r in raw_repos
        if r.get("private") is False and r.get("owner", {}).get("login", "").lower() == owner.lower()
    ]
    if len(owned_public) != expected_public:
        raise ValueError(
            f"Incomplete public repository list: got {len(owned_public)}, expected {expected_public}"
        )

    original_public = sorted(
        (r for r in owned_public if not r.get("fork")),
        key=lambda r: r["name"],
    )
    names = [r["name"] for r in original_public]

    releases: list[list[str]] = []
    languages: dict[str, dict[str, int]] = {}
    release_counts: dict[str, int] = {}
    repository_meta: dict[str, dict[str, Any]] = {}
    active_repositories = 0

    for item in original_public:
        name = item["name"]
        if not re.fullmatch(r"[\w.-]+", name):
            raise ValueError(f"Unexpected repository name: {name}")

        archived = bool(item.get("archived", False))
        disabled = bool(item.get("disabled", False))
        pushed_at = item.get("pushed_at") or ""
        is_active = False
        if not archived and not disabled and pushed_at:
            is_active = _parse_utc(pushed_at) >= cutoff_90d
        if is_active:
            active_repositories += 1

        repository_meta[name] = {
            "archived": archived,
            "disabled": disabled,
            "fork": False,
            "pushed_at": pushed_at,
        }

        repo_path = f"/repos/{owner}/{name}"
        sizes = get(repo_path + "/languages")
        if not isinstance(sizes, dict) or any(type(n) is not int or n <= 0 for n in sizes.values()):
            raise ValueError(f"Invalid language data for {name}")
        languages[name] = sizes

        if name.lower() == owner.lower():
            continue

        release_counts[name] = 0
        for page in range(1, MAX_RELEASE_PAGES + 1):
            rel_items = get(repo_path + f"/releases?per_page=100&page={page}")
            if not isinstance(rel_items, list):
                raise ValueError(f"Malformed release feed for {name}")
            for rel in rel_items:
                if rel.get("draft") is not False or rel.get("prerelease") is not False:
                    continue
                published_at = rel.get("published_at") or ""
                _parse_utc(published_at)
                release_counts[name] += 1
                releases.append([published_at, name, rel["tag_name"], rel["html_url"]])
            if len(rel_items) < 100:
                break
        else:
            raise ValueError(f"Release pagination limit reached for {name}")

    total_repos = max(cal["total_repositories"], expected_public)
    repo_scope = "accessible" if total_repos > expected_public else "public"

    return {
        "start": cal["start"],
        "end": cal["end"],
        "days": cal["days"],
        "weeks": cal["weeks"],
        "total_contributions": cal["total_contributions"],
        "active_days": cal["active_days"],
        "commits": cal["commits"],
        "repositories": names,
        "repository_meta": repository_meta,
        "public_repositories": expected_public,
        "total_repositories": total_repos,
        "repository_scope": repo_scope,
        "active_repositories": active_repositories,
        "excluded_language_repositories": [owner],
        "languages": languages,
        "release_counts": release_counts,
        "latest": max(releases) if releases else None,
        "refreshed": now.strftime("%Y-%m-%d %H:%M UTC"),
    }
