---
name: school-design-programme
description: Four Cunningham-based school theme designs (canvases + logos) to the Zuiddrecht standard; themes get built in thematiq only after Ruben's review
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Started 2026-10-05 on Ruben's ask: design canvases for De Wilgenboom (primary), Vaartveld College (secondary), Esdoornveen (mbo) and Warmtepompacademie (training agency), same screens as the Zuiddrecht canvas (https://claude.ai/artifact/QaVhkmB26mfFGJs8VWUDRF), each with its own logo, ~30 artboards, one canvas per organisation.

**Why:** Ruben wants the demo schools at the same design standard as the demo municipality; he called it portfolio-defining work.

**How to apply:** everything is under `~/memcap-work/school-design/` (STATE.md, DESIGN-BRIEF.md, TOOLS.md, logos/, ref/, one folder per organisation with its own STATE.md and canvas url). Ruben chose: themes are built in thematiq AFTER he reviews the designs; do not build them unasked. Wilgenboom canvas: https://claude.ai/artifact/QzAp1jcvvGXo42VNvNzz4f. Open decision for Ruben: the broker sign-in gap options in `broker-options.md`.

Related: [[design-canvas-artboards-need-a-local-render-check]]

**06 Oct update:** Ruben set a /goal on 05 Oct ~12:30 that supersedes "themes only after review": build the four themes in thematiq, implement the portals with their configuration in learniq, Opus 5.5 lanes with specs, match one to one, prove on a separate spin-up. Resume from `~/memcap-work/school-design/COORDINATOR-BRIEF.md` (state, PR list, merge recipes, lane ids). Wave 1 merged; wave 2 PRs open; proof instance :8092.

State through 9 Oct 2026 (c16bbb9a). Other canvases: Esdoornveen (mbo) https://claude.ai/artifact/TNqwYreg52nbrdBbSCW6M6, Vaartveld College (vo) https://claude.ai/artifact/HFS3T5chhjNu3TS2a4hR2B, Warmtepompacademie (training) https://claude.ai/artifact/LcPVsvj6aJgoVTP9js9JQ8; logos in `~/memcap-work/school-design/logos/` (the lane-built "Nodig" boards are second-hand, Esdoornveen werkproces/exam codes invented). Example-set to school mapping since learniq #1740: po Wilgenboom, vo Vaartveld, mbo Esdoornveen, training Warmtepompacademie; portal declarations `lib/Settings/portals/<set>.json`; example data pinned to Mon 5 Oct 2026 and shifted to the load week ([[learniq-demo-dates-shift-to-the-load-week]]). Ledgers: `~/memcap-work/school-design/PORTAL-PLAN.md` (gap matrix, deviations D-1.. accepted by the coordinator not Ruben: no grade calculator, hours per week, no invoices, 5 more), `~/memcap-work/portal-build/<lane>/STATE.md`, `~/memcap-work/portal-proof/` (INSTALL*.md, REPORT-2.md, run3-checks/<school>.md, side-by-side-run{1,2,3}/, pwdeps/). Proof instance :8092 with DigiD stub 4182 and eHerkenning stub 4183 (started on demand, killed by PID). Board e2e: `npx playwright test -c tests/e2e/portal-design.config.ts` then `node tests/e2e/portal-design/side-by-side.mjs`. Results: run 2 (8 Oct) 26/48, run 3 (9 Oct) 40/48 with a clean docs install; public pages near the boards, own-account pages far off (menu, two-column overview, detail/subject/course/documents/day-hours pages); next step proof run 4. Lane-split trap: audience pages are not in the portal JSON but in shared learniq PHP (`ParentSitePages`, `ParentRecordPage`, `ParentPortalCollections`, `StudentPortalCollections`, `PortalContributionProvider`), so split ownership by audience code with one shared lane for provider, data model and l10n; `PortalContributionProvider` is near phpmd's 1000-line limit, move lists into helpers. See [[a-fresh-learniq-school-portal-install-needs-operator-steps]].
