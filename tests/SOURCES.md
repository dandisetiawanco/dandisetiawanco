# Observatory build notes

Run `python3 scripts/generate_profile.py --offline --static` with Python 3.12, then `python3 -m unittest discover -s tests -v`. A live refresh uses GITHUB_TOKEN from the environment and no flags. The workflow requests a refresh every six hours, on manual dispatch, on profile-refresh events and on relevant pushes. GitHub may delay schedules. An unchanged payload keeps the original save time. Network errors, incomplete query pages and invalid data retain the previous snapshot with a workflow warning.

## Calendar and metric reconciliation

The REST API supplies owned public non-fork repositories, language bytes and published releases. Stable release counts exclude drafts, pre-releases and this profile. Language percentages use the sum of repository bytes, not file count or developer proficiency. The presentation groups all but the top four languages under Other.

GraphQL supplies four public contribution types across repositories, including public repositories outside the owned set. Each commit contribution row contributes its commitCount. Each issue, pull request and review contributes one. Dates use occurredAt converted to UTC. Private repository groups are skipped before aggregation. The query stops at 100 repository groups or an incomplete contribution page instead of publishing partial results.

The historical 181 total in d9e822f summed a GitHub calendar covering 2025-12-07 through 2026-12-08, including categories that calendar did not separate. Its 87 public commits were a separate measurement. The observatory retains the four-type definition from 3e07d17. For 2025-12-29 through 2026-12-27 both versions count 118 events, all qualifying commits. Other windows can differ. GitHub's own calendar can include repository creation and anonymized restricted activity.

Day zero is Monday at the start of the last 52 complete UTC weeks. Each week runs down-right from Monday to Sunday. Weeks advance up-right through 26 columns, then restart in the adjacent seven-row band. The tile center is projected from week modulo 26 and weekday plus seven times the band index. Zero stays flat. A positive count n gets a height of round(30 × √n) SVG units. Occlusion follows depth. The exact chronological days array is in data/profile.json.

## Art and licensing

Surveyor is constructed from SVG paths in scripts/robot.py. A 10-second CSS cycle animates the gimbal and eyes, with a five-second light cycle. The default image is static. Cover assets refresh only on static builds or changes to the two displayed metrics. The passport uses a precomputed 48 × 25 luminance sample. To resample after a geometry change, render assets/robot/surveyor.svg at its native 460 × 480 with a transparent background in Chromium, then run `python3 scripts/ascii_sample.py probe.png > design/probe.txt` with Pillow 13 and rebuild. Pillow is unnecessary for routine refreshes.

The local paths in design/icons.json are extracted from [Simple Icons 16.42.0](https://github.com/simple-icons/simple-icons/tree/16.42.0) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/), except LinkedIn. The [LinkedIn glyph](https://github.com/FortAwesome/Font-Awesome/blob/6.7.2/svgs/brands/linkedin.svg) is Font Awesome Free 6.7.2 by Fonticons, Inc., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), scaled and colored inside an original optical surround. The portfolio globe, studio volume and envelope are original navigation symbols. All trademarks belong to their owners.
