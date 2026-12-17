---
name: one-set-of-flow-screens
description: "Ruben 5 Nov 2026 (decision 379): all flow and automation screens are one canonical set under OpenRegister; apps keep variant boards that import the shared parts; one editor with a canvas mode and a list mode replaces the separate form editor"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-05T23:50:00.000Z
  visibility: public
---

Ruben, 5 Nov 2026: "We have a lot of different flow screens, we should unify them into one set of flow screens." Decided (decision 379):
- **Scope:** the 18 hand-drawn flow boards and buildiq's 3 Automatiseringen boards. The business-rule boards (BqBedrijfsregels, IqRegels, DqZaaktypeRegels, the rule test boards) stay separate.
- **Canonical set:** lives under OpenRegister, the fleet's single flow engine ([[or-flow-parity-programme]]). It has an overview, an editor, a run on the canvas, a test run, run history, a runs widget, and lifecycle and state boards.
- **App boards:** each app keeps a variant board that imports the shared parts and adds its own example flow and step types. Board ids stay the same.
- **One editor, two modes:** the canvas, and a list mode (trigger plus steps) that edits the same flow. List mode replaces the separate form editor CnEditFlowsModal ([[openbuild-edit-flows-ui]]).
- **Order:** boards first, then specs, then a build lane that aligns the nextcloud-vue CnFlow* family and moves humaniq and hermiq off the deprecated page types ([[the-flows-page-types-are-deprecated-in-nc-vue]]).

**Why:** the code was already one shared nextcloud-vue family, but every app drew its own flow boards, so the canon (the boards, decision 130) disagreed with itself.

**How to apply:** draw a new flow screen as a variant of the canonical OpenRegister set, never from scratch. Put a flow UI change in the shared set or the shared components, not in one app. Brief: `~/memcap-work/build-all/coverage/BUILD-FLOW-SCREENS.md`.

- 2026-11-05 (lane flow-design, same session): the set is drawn, design-system PR #1144 (main). 13 shared parts: `OrFlowKop` (with the Canvas / Lijst switch), `OrFlowPalet`, `OrFlowCanvas`, `OrFlowStappenlijst`, `OrFlowStap`, `OrFlowRunStap`, `OrFlowRunSamenvatting`, `OrFlowTestrunKaart`, `OrFlowRuns`, `OrFlowRunsWidget`, `OrFlowOverzichtTabel`, `OrFlowToestand`, `OrFlowLevenscyclus`. 8 canonical boards: `OrFlows`, `OrFlow`, `OrFlowLijst`, `OrFlowRun`, `OrFlowTestrun`, `OrFlowOverzicht`, `OrFlowDashboardWidget`, `OrFlowStaten`. The 14 app boards are variants, ids kept. Canvas and list mode render ONE flow JSON (`nodes` with id, kind, title, sub, col, row, optional app; `edges` as `[from, to, label]`), so the two modes cannot drift: a variant is that JSON plus the app's own `DqKop`, side bar and nav lines, which `~/memcap-work/build-all/coverage/flow-design/scratch/gen_boards.py` copies verbatim from the existing board. Spec PRs on development: openregister #5839, integriq #3027, dossiq #5244, pipelinq #3138, filinq #1838, hermiq #1310, larpinq #956, planninq #1057, buildiq #1250; the nextcloud-vue docs commit is a patch in the lane dir (push refused). Asks for the build lane, beyond what nextcloud-vue shows today: list mode, the Canvas / Lijst switch, readable edge conditions, a test run on an example payload, owner and health columns in the overview, run counters above the history. Lane log: `~/memcap-work/build-all/coverage/flow-design/LANE-LOG.md`.

- 2026-11-06 (lane fl-ncvue): library build open as nextcloud-vue draft PRs #2112 to #2118 (readable conditions, list mode, notices, retire the dialog, test payload, overview columns, run counters); OpenRegister `feat/flow-dry-run-payload` is a patch because the push was refused with `fatal error in commit_refs_rules`. 🔴 A condition does NOT live on the edge: the engine reads `exits[].condition` on the node and follows `edge.fromExit` (`FlowTokenRouter`); a `condition` written on an edge is ignored at run time. Read both, write only to the exit. `CnFlowEditModal` is the only remaining dialog; its one fleet caller is buildiq `src/views/AutomationsPage.vue`.

- 2026-11-06 (lane fl-fix, decision 384): 🔴 run status `stopped` is a SUCCESS end when an End step made it (every flow must have one), and a veto when the log entry carries `checkId`. Read `outcome` (openregister #6053) or `flowRunOutcome(run)` (nextcloud-vue #2123), never raw `status`, on any screen. The dry run now runs `validateConfig()` on described steps (#6052). The `filters[x]` trap is a query string on `/objects`; `filters[` in openregister and pipelinq `src` is plain JS, and their list stores flatten filters to top-level keys.
