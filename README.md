<picture>
  <source media="(max-width: 600px) and (prefers-reduced-motion: no-preference) and (prefers-color-scheme: dark)" srcset="assets/motion/compact-dark.svg">
  <source media="(max-width: 600px) and (prefers-reduced-motion: no-preference)" srcset="assets/motion/compact-light.svg">
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero/compact-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/hero/compact-light.svg">
  <source media="(prefers-reduced-motion: no-preference) and (prefers-color-scheme: dark)" srcset="assets/motion/hero-dark.svg">
  <source media="(prefers-reduced-motion: no-preference)" srcset="assets/motion/hero-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/hero-dark.svg">
  <img width="100%" src="assets/hero/hero-light.svg" alt="Dandi Setiawan — Full-Stack Engineer & AI Engineer. Building software. Engineering AI.">
</picture>

I’m **Dandi Setiawan**, a Full-Stack Engineer and AI Engineer in Bandar Lampung, Indonesia. I build software for desktop, web and mobile. I like working on the details people notice when something changes, like a message arriving on another device or an assistant pausing to ask permission.

[Portfolio](https://dandisetiawan.id) · [LinkedIn](https://www.linkedin.com/in/dandisetiawan-co/) · [Ngoprek Digital](https://ngoprekdigital.site) · [Email](mailto:dandisetiawan.co@gmail.com)

### Engineering Signal

<!-- signal:start -->

> **[Zura · Release v4.0.1](https://github.com/dandisetiawanco/zura/releases/tag/v4.0.1)** · Music & podcasts · 2026-12-26
>
> The same listening queue needs different controls on a phone and a desktop.

Snapshot saved 2026-12-29 13:20 UTC · [Public activity](#engineering-activity)

<!-- signal:end -->

## Selected Work

### [AgentOS](https://github.com/dandisetiawanco/AgentOs) / From request to receipt

**AI engineering · [Developer preview](https://github.com/dandisetiawanco/AgentOs/blob/HEAD/CHANGELOG.md)**

“Create folder deliverables.” Even a short instruction leaves a desktop assistant with two questions. Where can it write, and how will it know the folder exists?

[![AgentOS offline test conversation and the corresponding tool execution timeline](assets/projects/agentos/interface.jpg)](https://github.com/dandisetiawanco/AgentOs/tree/HEAD/assets/screenshots)

AgentOS pairs a Tauri desktop client with a local Python service. A model can propose different plans for the same request. The [LangGraph orchestrator](https://github.com/dandisetiawanco/AgentOs/blob/HEAD/backend/agentos/agents/orchestrator.py) checks the proposed tools and arguments. It can block a step, allow it or pause for approval.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture/agentos-dark.svg">
  <img width="100%" src="assets/architecture/agentos-light.svg" alt="The runtime evaluates a plan, requests approval when needed, runs the permitted tool and verifies the result.">
</picture>

Permissions are checked again at execution. A separate verifier evaluates the result, and an audit log records the steps. The screenshots show an offline test run.

### [Aurel](https://github.com/dandisetiawanco/aurel-app) / A conversation in two places

**Full-stack engineering · Early access**

A message appears in an open conversation and changes the preview in the inbox. Those two views have to agree, even after the connection drops.

[![Aurel inbox, private conversation and social feed in the Flutter app](assets/projects/aurel/interface.jpg)](https://github.com/dandisetiawanco/aurel-app/tree/HEAD/assets/screenshots)

Aurel’s Flutter client has web and macOS launch targets. FastAPI authenticates the [WebSocket connection](https://github.com/dandisetiawanco/aurel-app/blob/HEAD/backend/app/api/ws.py). The backend commits messages to SQLite through SQLAlchemy before notifying connected clients.

The [two-user integration test](https://github.com/dandisetiawanco/aurel-app/blob/HEAD/backend/tests/test_api.py) follows messages and reactions across authenticated sessions.

### [Zura](https://github.com/dandisetiawanco/zura) / One player, two scales

**Product engineering · [v4.0.1 for Android, macOS and Windows](https://github.com/dandisetiawanco/zura/releases/tag/v4.0.1)**

[![Zura Now Playing on Android and the desktop home library with playback controls](assets/projects/zura/interface.jpg)](https://github.com/dandisetiawanco/zura/tree/HEAD/docs/screens)

Android gives the current track a full screen. On desktop, playback controls stay in reach while you browse. The phone player uses Kotlin, Compose and Media3. The desktop app uses React and Electron.

Zura Flow is Ngoprek Digital’s interface redesign of [NepTune / OpenTune](https://github.com/justshivv/Opentune). The playback foundation comes from upstream. [GPL-3.0](https://github.com/dandisetiawanco/zura/blob/HEAD/LICENSE) · [Third-party notices](https://github.com/dandisetiawanco/zura/blob/HEAD/THIRD_PARTY_NOTICES.md)

<details>
<summary><strong>Five more engineering projects</strong></summary>

- [OmniDesk](https://github.com/dandisetiawanco/Omnidesk) · Desktop automation preview connecting a Tauri shell to Python tools and local or cloud models.
- [Ledger](https://github.com/dandisetiawanco/Ledger) · Accounting implementation that checks double-entry postings with Spring Boot and PostgreSQL.
- [TalentOS](https://github.com/dandisetiawanco/TalentOS) · Hiring portfolio project with a Next.js candidate portal and FastAPI review workflows.
- [InfraOS](https://github.com/dandisetiawanco/InfraOS) · Go observability implementation with service metrics and a separate synthetic demo mode.
- [Velora Finance](https://github.com/dandisetiawanco/velora-finance) · Next.js finance preview that calculates cash flow from SQLite transactions.

</details>

## Technology Atlas

**Languages** · TypeScript, Python, Kotlin, Rust, Dart, Java, Go<br>
**Frontend** · React and Next.js<br>
**Backend** · FastAPI, WebSockets and Spring Boot<br>
**AI engineering** · LangGraph planning, Ollama and cloud model APIs<br>
**Data systems** · SQLite, PostgreSQL and SQLAlchemy<br>
**Mobile & desktop** · Flutter, Jetpack Compose, Tauri and Electron<br>
**Infrastructure** · Docker, Prometheus and GitHub Actions

## Engineering Journal

<!-- journal:start -->

- 26 Dec 2026 · [Zura · Release v4.0.1](https://github.com/dandisetiawanco/zura/releases/tag/v4.0.1)
- 25 Dec 2026 · [Zura · Release v4.0.0](https://github.com/dandisetiawanco/zura/releases/tag/v4.0.0)
- 01 Dec 2026 · [Velora Finance · Pre-release v0.1.0](https://github.com/dandisetiawanco/velora-finance/releases/tag/v0.1.0)
- 30 Nov 2026 · [Aurel · Source update · Early access messaging and social feed](https://github.com/dandisetiawanco/aurel-app/commit/e13f867e075fec785e9d02b6a64a6a1a451b1597)
- 26 Nov 2026 · [Ledger · Source update · Accounting workspace](https://github.com/dandisetiawanco/Ledger/commit/515424362c994a501ee690fead4f796e361eb428)

<!-- journal:end -->

## Engineering Activity

<!-- activity:start -->

**118 contributions** over 17 active days · 118 public commits

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/analytics/activity-dark.svg">
  <img width="100%" src="assets/analytics/activity-light.svg" alt="Cumulative contributions over 52 weeks, rising from zero to 118.">
</picture>

Each step adds one week of public activity. The busiest week accounted for 67 contributions.

[GitHub API snapshot](data/profile.json) · 2025-12-29 to 2026-12-27 UTC · Saved 2026-12-29 13:20 UTC

GitHub counts qualifying commits, issues, pull requests and reviews on public repositories. Active days include at least one such event. Private activity and repository creation are excluded.

<!-- activity:end -->

---

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/identity/signature-dark.svg">
  <img width="440" src="assets/identity/signature-light.svg" alt="Dandi Setiawan — Software. Intelligence. Systems.">
</picture>

**Building software. Engineering AI.** I’m open to full-stack and AI engineering roles and technical collaborations.

[Portfolio](https://dandisetiawan.id) · [LinkedIn](https://www.linkedin.com/in/dandisetiawan-co/) · [Ngoprek Digital](https://ngoprekdigital.site) · [dandisetiawan.co@gmail.com](mailto:dandisetiawan.co@gmail.com)
