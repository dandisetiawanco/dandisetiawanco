# Engineering Glass

Python 3.12 and its standard library build the profile. Run `python3 scripts/generate_profile.py --offline --static` after design changes, then `python3 -m unittest discover -s tests -v`. The hero uses system Helvetica or Arial and a system monospace for the edition line. Its optical facets share paths with the static DS signature. A 12-second reflection runs only where the browser reports no reduced-motion preference. The lettering and mark render without animation.

## Gallery sources

For a static gallery rebuild, install Pillow 13.0.0 in a separate environment. Run `python3 scripts/gallery.py PATH` with a directory containing public checkouts named AgentOs, aurel-app and zura. The script reads blobs at the pinned commits below with git show. It crops and scales the captures, retaining their original interface colors. Review the original notices before redistributing them.

- [AgentOS](https://github.com/dandisetiawanco/AgentOs/tree/0ea98939f61656f7dfd8f16dc11ed758519ad093/assets/screenshots) · Conversation and execution detail from assistant-dark and tasks-inspector, in offline test mode. Apache-2.0.
- [Aurel](https://github.com/dandisetiawanco/aurel-app/tree/40178d588b51f7dbb63ae1d371b853db6139895d/assets/screenshots) · Screens 04, 13 and 06. © Ngoprek Digital, all rights reserved.
- [Zura](https://github.com/dandisetiawanco/zura/tree/67cb0b3526cf9719264ccebcfd43c6b95a571bfe/docs/screens) · V4 macOS home and Android Now Playing. Derived from NepTune / OpenTune under GPL-3.0. See the [notices](https://github.com/dandisetiawanco/zura/blob/67cb0b3526cf9719264ccebcfd43c6b95a571bfe/THIRD_PARTY_NOTICES.md).

## Refresh contract

The main workflow requests a snapshot at minute 17 every six hours UTC, on manual dispatch, on profile-refresh events and on relevant pushes. GitHub may delay schedules. Use GITHUB_TOKEN for a local live build, omitting both offline and static flags. Only the snapshot, cumulative plot and managed Markdown sections change on refresh.

- The REST API supplies public owned non-fork repository names and up to five recent releases per project. Drafts and the profile repository are excluded. Release counts are sample sizes used to detect missing feeds.
- The journal merges those releases with reviewed commit SHAs in config/profile.json. The spotlight uses the newest eligible journal entry in the projects registry. Set spotlight to an exact registered repository name to override, or null for automatic selection. Each registry tuple supplies display name, discipline and summary. Only add reviewed public milestones.
- GraphQL supplies counts for public commits, issues, pull requests and reviews grouped by public repository. The plot accumulates 52 completed Monday–Sunday UTC weeks. Active days count distinct UTC event dates. The authenticated calendar is never published.
- An unchanged payload retains its original save time. API failures, empty feeds and query limits preserve the last verified snapshot and log warnings. Check the saved date and workflow warnings. The current query stops at 100 repository groups or more than 100 events per group. Extend pagination before increasing these limits.
