---
name: gate19-honest-coverage-program
description: "Overnight program driving all 13 non-ExApp apps to honest 100% gate-19 e2e (real UI tests, not exclude-padding)"
metadata:
  node_type: memory
  type: project
  originSessionId: f801a21e-35d1-4e61-8b19-00af087c774e
  hub: hub_programmes
  visibility: public
---

2026-06-05/06: Drove all 13 non-ExApp apps (core 11 + openbuild + decidesk + opencatalogi + zaakafhandelapp — actually the set is openregister, opencatalogi, openconnector, docudesk, nldesign, launchpad, softwarecatalog, larpingapp, zaakafhandelapp, procest, pipelinq, openbuild, decidesk) to **honest 100% gate-19 e2e coverage** (real UI test per surface; `@e2e exclude` only for true backend/internal; API-direct specs → Newman). Done as an autonomous overnight run: **one sub-agent per app, each in its own git worktree** under `~/gate19-worktrees/<app>`, branch `test/gate19-honest-coverage`, **commit+push after every step** (crash-safe — survives laptop standby). Durable tracker + the fixed gate at `~/gate19-worktrees/{PROGRESS.md,check_e2e_coverage.py}`.

**FINAL (all 13 at 0 uncovered, pushed):** nldesign 31/408/0 · larpingapp 101/190/0 · openconnector 0/149/0 · openbuild 59/349/0 · decidesk 60/93/0 · openregister 52/3117/0 · procest 18/850/0 · softwarecatalog 4/49/0 · pipelinq 41/1799/0 · launchpad 137/2245/0 · docudesk 42/264/0 · opencatalogi 21/77/0 · zaakafhandelapp 22/1/0.

**Keystone gate fix (hydra PR #31):** the gate's whole-spec `@e2e exclude` detector matched the phrase ANYWHERE in a Purpose line, so prose ("…scenarios annotated @e2e exclude below") falsely excluded whole specs. Fixed by anchoring to a standalone directive (`_parse_whole_spec_exclusion`). Impact was narrow (mainly larpingapp 8/283/0→28/182/81) — most big exclude counts are legitimately backend.

**Big wins:** docudesk SPA render blocker ROOT-CAUSED + FIXED (mount selector: main.js mounts `#content` but template had `id="docudesk"` → aligned to `#content`, matching openbuild/pipelinq; docudesk#143). openregister 15 API-direct specs relocated out of the Playwright UI project → Newman-mapped. pipelinq/launchpad: dozens of "covered by PHPUnit" excludes that hid real detail/edit/reporting/widget UI converted to real tests.

**USER CORRECTION applied — NC dashboard widgets ARE testable:** apps render NC dashboard widgets on their own dashboard page (manifest type:"dashboard"→CnDashboardPage) AND/OR the core `/apps/dashboard` host (via `OCA.Dashboard.register` + `lib/Dashboard/*Widget.php`). A widget RENDER scenario (frame/title/empty/loading/error state, data-independent interaction) is a REAL UI test — only widget INTERNALS stay excluded (config JSON-schema, IconRenderer/render-function dispatch, CSS computed-dimension, REST placement API, GridStack drag internals, backend aggregation). Reclass sweep: +56 launchpad (route-mock empty/loading/error per widget), +2 larpingapp, +2 pipelinq, +1 procest, +2 opencatalogi & +3 docudesk (on /apps/dashboard via the Customize picker), openregister deepened; decidesk/openbuild no-op (already-covered / #41-blocked).

**HARD-WON ORCHESTRATION LESSONS (for the next fleet sub-agent run):**
- Sub-agents are **Edit/Write-DENIED by default** + the worktree path was outside allowed dirs → add `Edit/Write/Read(/home/rubenlinde/gate19-worktrees/**)` + the dir to `additionalDirectories` in `.claude/settings.local.json` BEFORE launching (else agents either block or hack around via Bash heredocs).
- Sub-agents must **NOT use the browser MCP tools (mcp__browser-*)** — it gets the run KILLED. Live-verify ONLY via `timeout NNN npx playwright test`.
- **Live-verify hangs stall agents** (npm install / playwright run) → wrap ALL live cmds in `timeout`, make live OPTIONAL, never wait on a background process. The GATE (static) is the deliverable.
- **Concurrency ~2** — 4+ concurrent heavy agents trip Anthropic's transient rate-limiter; the Claude usage cap (resets 21:00 Amsterdam) hard-kills all in-flight agents at 0 tool-uses. Relaunch from the pushed branch (crash-safe).
- Watchdog kills an agent after 600s no-progress; relaunch in the same worktree (it continues from pushed state).

**CAVEATS / FOLLOW-UPS (told user):** live-verify only confirmed on nldesign(42/42)/larpingapp(99/99)/decidesk before NC/Docker went down (Docker Desktop WSL integration dropped on standby) — the rest are gate-verified + authored to proven patterns and need a live `npx playwright test` once Docker Desktop is restarted (`docker start nextcloud`). openbuild's builder/widget scenarios are blocked on nc-vue **#41** (nested CnAppRoot routing — BuilderHostView unresolved by CnPageRenderer); 12 specs stay quarantined until that ships. zaakafhandelapp = greenfield bootstrap (Playwright harness + 9 core surfaces; ~35 secondary views = follow-up). softwarecatalog's 16 real manifest-page UI tests aren't gate-counted (their scenarios live in un-promoted openspec/changes/fe-* — promote to openspec/specs/). hydra PR #31 pending merge. Branches are NOT yet PR'd to each app's development — open PRs after live-verify.
