<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero/compact-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/hero/compact-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero/hero-dark.svg">
  <img width="100%" src="assets/hero/hero-light.svg" alt="Dandi Setiawan — Building software. Engineering AI.">
</picture>

**Engineering Index / 2027**

I’m Dandi Setiawan, a Full-Stack Engineer and AI Engineer based in Bandar Lampung, Indonesia. I build web, desktop and mobile applications. I’m especially interested in the moments when software needs to hand control back to a person, from approving an agent’s next step to changing what plays next.

[Portfolio](https://dandisetiawan.id) / [LinkedIn](https://www.linkedin.com/in/dandisetiawan-co/) / [Ngoprek Digital](https://ngoprekdigital.site) / [Email](mailto:dandisetiawan.co@gmail.com)

## Engineering Practice

**01 — Software Engineering**<br>
I connect interfaces to APIs and databases, from live messaging to double-entry bookkeeping.

**02 — Artificial Intelligence**<br>
I build agents that turn requests into reviewable plans, run tools and check the results.

**03 — Product & Systems**<br>
I design for the device in use, whether that means a one-handed player or a desktop workspace with room to inspect a task.

## Selected Work

Three projects that explore how people direct software, communicate and listen.

### 01 — [AgentOS](https://github.com/dandisetiawanco/AgentOs)

**Desktop AI · Developer preview**<br>
A local-first assistant that turns a request into a sequence of desktop actions.

[![AgentOS task inspector with a plan and execution history](assets/projects/agentos/interface.jpg)](https://github.com/dandisetiawanco/AgentOs/tree/HEAD/assets/screenshots)

The inspector above shows an offline test run. The Tauri desktop app connects to a Python service that uses LangGraph to plan tasks. You can trace each step back to the request.

[Source](https://github.com/dandisetiawanco/AgentOs) · [Execution model](#engineering-intelligent-systems)

### 02 — [Aurel](https://github.com/dandisetiawanco/aurel-app)

**Communication · Early access**<br>
Aurel brings private conversations and a social feed into one Flutter app.

[![Aurel’s chat list, dark conversation view and social feed](assets/projects/aurel/interface.jpg)](https://github.com/dandisetiawanco/aurel-app/tree/HEAD/assets/screenshots)

The chat list and conversation view need to agree when a message arrives. A shared Flutter client listens for WebSocket events from FastAPI. SQLAlchemy stores messages in SQLite so a conversation can outlast its connection.

[Source](https://github.com/dandisetiawanco/aurel-app) · [WebSocket handler](https://github.com/dandisetiawanco/aurel-app/blob/HEAD/backend/app/api/ws.py)

### 03 — [Zura](https://github.com/dandisetiawanco/zura)

**Music & podcasts · [v4.0.1 for Android, macOS and Windows](https://github.com/dandisetiawanco/zura/releases/tag/v4.0.1)**

[![Zura’s macOS queue alongside Now Playing on Android](assets/projects/zura/interface.jpg)](https://github.com/dandisetiawanco/zura/tree/HEAD/docs/screens)

On desktop, the queue sits beside search results. On Android, Now Playing gives the artwork and controls the full screen. The Android player uses Kotlin, Compose and Media3. The desktop builds use React and Electron.

Zura is Ngoprek Digital’s redesign and adaptation of [NepTune / OpenTune](https://github.com/justshivv/Opentune). The playback foundation comes from upstream. Zura Flow introduces the new interface across devices.

[Source](https://github.com/dandisetiawanco/zura) · [GPL-3.0](https://github.com/dandisetiawanco/zura/blob/HEAD/LICENSE) · [Third-party notices](https://github.com/dandisetiawanco/zura/blob/HEAD/THIRD_PARTY_NOTICES.md)

### Additional Engineering Projects

- [OmniDesk](https://github.com/dandisetiawanco/Omnidesk) · Desktop automation — A Tauri and Python preview connects desktop tools to local and cloud models.
- [Ledger](https://github.com/dandisetiawanco/Ledger) · Accounting — A Spring Boot and PostgreSQL implementation checks that journal entries balance.
- [TalentOS](https://github.com/dandisetiawanco/TalentOS) · Hiring — A Next.js and FastAPI portfolio project tracks candidates through review.
- [InfraOS](https://github.com/dandisetiawanco/InfraOS) · Observability — A Go implementation collects service metrics and includes a synthetic demo mode.
- [Velora Finance](https://github.com/dandisetiawanco/velora-finance) · Finance — A Next.js and SQLite preview calculates cash flow from transactions.

## Engineering Intelligent Systems

In [AgentOS](https://github.com/dandisetiawanco/AgentOs/blob/HEAD/backend/agentos/agents/orchestrator.py), the model proposes a plan. Its suggestions can vary. Application code checks each tool and its arguments, then allows the step, blocks it or asks for approval.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture/agentos-dark.svg">
  <img width="100%" src="assets/architecture/agentos-light.svg" alt="Plan, check policy, request approval when required, run the tool and verify its output.">
</picture>

The runtime checks permissions again before calling the tool. A successful call still needs to pass a separate verification step. The audit log helps explain what happened when the result differs from the plan.

## Technology Index

**Languages** · TypeScript, Python, Rust, Kotlin, Dart, Java, Go<br>
**Frontend** · React, Next.js<br>
**Backend** · FastAPI, Spring Boot, WebSockets<br>
**AI engineering** · LangGraph, Ollama, cloud model APIs<br>
**Data** · PostgreSQL, SQLite, SQLAlchemy<br>
**Mobile & desktop** · Flutter, Jetpack Compose, Tauri, Electron<br>
**Infrastructure** · Docker, Prometheus, GitHub Actions

## Engineering Journal

<!-- live:start -->

- 26 Dec 2026 · [Zura · Release v4.0.1](https://github.com/dandisetiawanco/zura/releases/tag/v4.0.1)
- 25 Dec 2026 · [Zura · Release v4.0.0](https://github.com/dandisetiawanco/zura/releases/tag/v4.0.0)
- 01 Dec 2026 · [Velora Finance · Pre-release v0.1.0](https://github.com/dandisetiawanco/velora-finance/releases/tag/v0.1.0)
- 30 Nov 2026 · [Aurel · Early access messaging and social feed](https://github.com/dandisetiawanco/aurel-app/commit/e13f867e075fec785e9d02b6a64a6a1a451b1597)
- 26 Nov 2026 · [Ledger · Accounting workspace](https://github.com/dandisetiawanco/Ledger/commit/515424362c994a501ee690fead4f796e361eb428)

## Engineering Activity

**17 public repositories** · 118 contributions · 118 public commits · 17 active days

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/analytics/activity-dark.svg">
  <img width="100%" src="assets/analytics/activity-light.svg" alt="Weekly public contributions from oldest to newest. Peak of 58 in one week.">
</picture>

Most project commits · zura (28) · TalentOS (18) · AgentOs (11)

Weekly totals from 2025-12-30 through 2026-12-28 UTC. GitHub counts qualifying public commits, issues, pull requests and reviews. Active days have at least one of these contributions. Repository count covers current owned public repositories excluding forks. Private activity and repository creation are excluded.

[GitHub API snapshot](data/profile.json) · Refreshed 2026-12-29 13:04 UTC

<!-- live:end -->

## Let's build something useful.

I’m open to Full-Stack Engineering and AI Engineering roles, technical collaborations and projects that solve practical problems.

[Portfolio](https://dandisetiawan.id) / [LinkedIn](https://www.linkedin.com/in/dandisetiawan-co/) / [Ngoprek Digital](https://ngoprekdigital.site) / [dandisetiawan.co@gmail.com](mailto:dandisetiawan.co@gmail.com)

---

**Dandi Setiawan**<br>
Software / Intelligence / Systems
