# Profile maintenance

Use Python 3.12. Run `python3 scripts/generate_profile.py --offline --static` to rebuild from the saved snapshot. For live data, set GITHUB_TOKEN through the environment and omit both flags. Run `python3 -m unittest discover -s tests -v` before committing.

Static project images are JPEG layouts of public application captures. The source links below preserve the versions shown. Check the original notices before redistributing captures.

- [AgentOS](https://github.com/dandisetiawanco/AgentOs/tree/0ea98939f61656f7dfd8f16dc11ed758519ad093/assets/screenshots) · Upper detail of tasks-inspector.png in offline test mode. Apache-2.0.
- [Aurel](https://github.com/dandisetiawanco/aurel-app/tree/40178d588b51f7dbb63ae1d371b853db6139895d/assets/screenshots) · Screens 04, 13 and 06, cropped below the conversation and feed. © Ngoprek Digital, all rights reserved.
- [Zura](https://github.com/dandisetiawanco/zura/tree/67cb0b3526cf9719264ccebcfd43c6b95a571bfe/docs/screens) · V4 macOS queue and Android Now Playing. Derived from NepTune / OpenTune under GPL-3.0. See the [notices](https://github.com/dandisetiawanco/zura/blob/67cb0b3526cf9719264ccebcfd43c6b95a571bfe/THIRD_PARTY_NOTICES.md).

The journal combines published GitHub releases with reviewed commits in config/profile.json. Add a commit only after checking its implementation. The 52-week chart ends on the last complete UTC day. A refresh that reaches a query limit or receives incomplete data keeps the last snapshot and logs a warning. Check workflow warnings before treating a green run as fresh data.
