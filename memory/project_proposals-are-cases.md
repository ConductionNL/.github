---
name: proposals-are-cases
description: "dossiq's voorstel/parafering surface was retired 2026-09-04 (PR #1796); a proposal is a case whose case type requires a decision, and the abstraction was already shipped"
metadata:
  node_type: memory
  type: project
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T04:48:49.297Z
  hub: hub_programmes
  visibility: public
---

✅ **Merged 2026-09-04, dossiq#1796** (`development` @ `7898508d`). ~17,400
deletions across 200 files.

**The model.** A voorstel is not a record of its own: it is a **case whose case
type requires a decision**. dossiq already carried that in three pieces, and
`proposal` duplicated it:

| piece | where |
|---|---|
| which decision a case type needs | `caseType.decisionTypes` |
| the sign-off chain | `caseType.workflowDefinition` (a flow, human steps) |
| raising it | `DossiqRequestDecisionNode` → decidiq, suspends, resumes on `DecisionConcludedEvent` |
| the outcome | `case.decisions` |

The three besluitvorming case types (College-besluit, Raadsbesluit,
Mandaatbesluit) ARE that abstraction and survive untouched, keeping their
`Voorstel opstellen` status and `Steller` role: **that word is the case type's own
vocabulary**, not the retired schema.

**Retired:** schemas `proposal`, `parafeerroute`, `parafeeractie`,
`paraferingAuditEntry`; routes `/voorstellen`, `/voorstellen/:id`,
`/settings/parafeerroutes/:id`; the `Voorstellen` menu entry and `proposal`
deepLink; ~21 PHP classes; six specs; five sibling changes
(`parafering-to-decidiq`, `parafering-runtime-to-decidiq`,
`parafering-runs-as-a-flow`, `approval-routes-are-flows`, `bw-voorstellen-view`).

**NOT from decidiq.** It had been here since the `procest` days. It stayed because
`docs/decisions/besluitvorming-vs-decidesk.md` (2026-06-22) recommended keeping it
and NOT folding into decidesk; five later changes went the other way and nobody
revoked the doc. Now marked SUPERSEDED. **A stale decision doc keeps deciding.**

**Gate-53:** no `removals` waiver was added and none was owed, because the PAGE
was deleted rather than hidden. That answered the open question in
`src/menu-layout.json` from 2026-09-02.

**Two defects the retirement found:**
- `voorstelReminder` POSTed to `/apps/dossiq/api/notifications/parafering-reminder`,
  a URL absent from `routes.php` at every commit. Always 404, into an empty catch.
- 🔑 **An unknown guard type evaluates `passed: false` in `GuardRegistry`.**
  Deleting `VoorstelStatusGuard` while the bvw bundles still declared a
  `voorstelStatus` guard would have stranded every besluitvorming case at
  `Parafering` on every install, logging only "Onbekende guard". Guard class and
  guard entry MUST go in one commit.

**Collision:** dossiq#1788 merged ~440 lines WIRING this up (`RaiseParaferingAction`,
reworked `ParaferingRaiseService`, 257-line test) twenty minutes before the
retirement pushed. Deleted here; its flow-adoption and group-seeding parts survive.
Ruben was told and proceeded. See
[[check-for-a-parallel-fix-before-building-one]].

Stored rows are NOT deleted, and `RenameDutchColumns` / `RenameDutchSchemaSlugs`
keep their `voorstel` entries: they migrate rows an upgrading install still holds.
