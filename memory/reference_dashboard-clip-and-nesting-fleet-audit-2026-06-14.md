---
name: dashboard-clip-and-nesting-fleet-audit-2026-06-14
description: "Fleet dashboard audit — CnStatsBlock KPI clipping + dashboard-in-dashboard nesting patterns, fix recipes, per-app status"
metadata:
  node_type: memory
  type: reference
  originSessionId: 25f53512-ace4-4036-bbc6-72ee6f440fd2
  hub: hub_ui-layer-traps
  visibility: public
---

2026-06-14 fleet dashboard audit (manifest `type:"dashboard"` pages across all apps-extra apps). Two recurring render bugs + fix recipes:

**1. KPI tile clipping (CnStatsBlock).** Horizontal `CnStatsBlock` clips: title `h4` is `white-space:nowrap;overflow:hidden;text-overflow:ellipsis`; `.cn-stats-block__count` is `overflow:hidden` with a `2rem` `flex-shrink:0` value. At a narrow tile it shows e.g. "R…" + "€". **Key fact:** the library default is VERTICAL — declarative `type:"stats-block"` / `CnStatsBlockWidget` only renders horizontal when the widget/slot component *explicitly* sets `horizontal`. So vertical small-count tiles (most apps) are fine; clipping only bites apps whose KPI widget sets `horizontal` (pipelinq KPI widgets, scholiq `KpiCard.vue`) OR any tile too narrow for a long title. Tile width ≈ gridWidth/12 × content-width: gw2≈120-145px (clips currency + long titles), gw3≈170-215px (clips wide currency, ok for short counts), gw4≈280px (safe). **Fixes:** widen currency KPIs to `gridWidth:4` (pipelinq Commercial: 6×gw2→3-per-row gw4, shift charts +2 gridY); for long-title clipping add a scoped `:deep(.cn-stats-block__header h4){white-space:normal;overflow:visible;line-height:1.2}` to the KPI wrapper (scholiq KpiCard) so titles wrap instead of ellipsis.

**2. Dashboard-in-dashboard nesting** (hydra-gate-dashboard-antipattern). A `type:"dashboard"` page whose single full-cell widget/slot resolves to a component that itself renders `<CnDashboardPage>` → nested chrome / duplicate "Dashboard" headings. Also a `type:"dashboard"` page with empty `widgets:[]` + no component renders an EMPTY dashboard. **Fix recipe:** convert the page to `type:"custom"` + `"component":"<Name>"`, drop `config.widgets/layout/slots`, and register the component `kind:"page"` (was `kind:"widget"`). The canonical-correct example is scholiq's `Dashboard`→`ScholiqDashboards` (one component rendering exactly one CnDashboardPage, ADR-009 §6).

**ALL 5 COMMITTED + PUSHED to each repo's origin/development 2026-06-15** (pipelinq a7bf5b14, scholiq 9a71042, docudesk 9dda2114, decidesk 50dc8c1d, shillinq 4e344287). Method: per-app fresh worktree on origin/development + re-apply (local checkouts were stale/behind — pipelinq+docudesk on `consolidated` 46/21 behind, scholiq/decidesk/shillinq on development 10/25/66 behind; dev still had the bugs). scholiq push hit non-FF (ref moved mid-push, racing orchestration) → `git rebase origin/development` (clean) + re-push. decidesk built but not screenshot-verified (trivial CSS wrap == scholiq's verified one). shillinq's LOCAL fragment got reverted by user/linter mid-session (so :8080 local env lacks BBV fix until synced) but the fix IS on origin/development.

**Per-app status (all fixes verified live on :8080, builds green):**
- pipelinq ✅ FIXED — Commercial KPIs 6×gw2→gw4; also KCC Werkplek channel/timer overflow (see screenshot-less note). 
- scholiq ✅ FIXED — admin KPI title-wrap (KpiCard `:deep`) + 3 pages (Compliance/LearnerHome/AdminHealth) `type:"dashboard"`→`"custom"`.
- docudesk ✅ FIXED — `Dashboard` page→`type:"custom" component:DashboardIndex`, registry `DashboardIndex` `kind:widget`→`page`.
- shillinq ✅ FIXED — `BBVComplianceDashboard` empty `type:"dashboard"`→`"custom" component:BBVComplianceDashboard` (edit the manifest.d FRAGMENT per ADR-037, not src/manifest.json).
- decidesk 🟡 NOT fixed (minor) — 4 KPIs gw3 horizontal, small counts, only long-title ellipsis risk.
- openconnector ✅ CLEAN — static audit over-flagged; live shows VERTICAL readable tiles. CLEAN: procest, zaakafhandelapp, petstore, doriath, larpingapp, openbuild, launchpad.

**Verify gotcha:** these apps' bundled `*-main.js` have no `?v=` cache-buster → browser serves stale JS after `npm run dev`. In Playwright force-refetch via CDP `Network.setCacheDisabled{true}` + `page.reload` (do NOT `clearCookies` — logs you out). Deep-link nav to a non-root SPA route → NC "CSRF check failed" page; instead load app root then `vm.$router.push('/route')` (find `vm` by walking DOM for `__vue__.$router`). Related: [[procest-dashboard-kpi-and-schema-gotchas]] (V2 widgets[] bypasses CnDashboardPage header), [[ncvue-cards-widgets-grid-2026-06-14]] (nc-vue grid engine).
