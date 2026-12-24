---
name: an-exclusion-can-hide-a-feature-that-was-never-built
description: "26 of 39 fleet exclusions cite a PHPUnit class whose IMPLEMENTATION is also absent, so the scenario is not untested, it is unbuilt."
metadata:
  node_type: memory
  type: reference
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T11:25:08.007Z
  hub: hub_gates-detection-logic
  visibility: public
---

Measured 2026-09-08 with gate-113 (`check_exclusion_evidence.py`) across all 21
core apps. 39 exclusions cite a `*Test` class that does not exist. Splitting
them by whether the class under test exists is the interesting part:

    implementation ALSO absent    26   never built OR removed — see below
    implementation exists         13   the test was deleted or renamed

    dossiq 15 · hermiq 3 · pipelinq 2 · shillinq 2 · filinq 1 · larpinq 1 ·
    learniq 1 · decidiq 1

⚠️ **CORRECTED: "absent" is not the same as "never built", and I got this
wrong first.** I checked `lib/Service/GeoService.php` by exact name, found
nothing, and concluded dossiq's GIS feature was never built. It was.
`git log --all` shows `5db6f53d3 procest gis-integration: geo service + WFS +
map viewer` creating those classes and `bac6f7073` REMOVING them when the
capability migrated to OpenRegister's maps-overview surface (issue #112,
ADR-022). `appinfo/routes.php` says so in a comment I had not read.

🔑 **So the real finding is a RETIREMENT FOLLOW-THROUGH GAP**, and it is more
useful than the one I thought I had. dossiq's `gis-integration` spec is
correctly `status: done` — the capability is delivered, elsewhere — while its 7
exclusions still cite classes the migration deleted. The exclusion is doing
double duty: it removes the scenario from e2e coverage AND makes it look
handled, so nothing reports that its named evidence went with the migration.

**Always `git log --all -- <path>` before saying "never built".** The two cases
need opposite fixes: repoint the citation (retired) versus build or descope
(never built).

**The measured split, once history is consulted — 14 RETIRED, 5 never there:**

    dossiq   8  GIS -> OpenRegister maps-overview (#112); supplier/citizen-portal
                + mobile-inspection backend removed in 062d9dede
    shillinq 3  SettingsController (NC coding-standard adoption 1f95200d7);
                Health/Metrics (AppHost adoption a390c13ed)
    pipelinq 1  AvgRequestService -> OpenRegister DSAR engine (ADR-047 Phase 3)
    decidiq  1  BoardMeetingService (C3 retire-board-portal)
    keepiq   1  SecretRequestService (the doriath -> keepiq rename, #414)
    hermiq   1  HermiqScheduledFlowSourceTest -> added d000fd75 (#115), deleted
                8408a75a (#134, "delete hermiq's second flow engine"), with the
                whole agentflow store. CORRECTED 2026-09-08: I had this in the
                "never written" column.
    ---
    larpinq  1  MigrationTest                        (never in any commit)

⚠️ **hermiq's FlowLogicTest / FlowDeadEndTest and filinq's
ProcessingLogControllerTest were BOTH miscounted here.** They are CROSS-REPO
citations: those files exist in openregister. gate-113 gained a cross_repo
bucket for exactly this (.github #708/#713). So of the 39, only ONE was truly
never written.

🔑 **Every retired one names the migration that deleted it.** This is the same
follow-through gap as
[[a-retired-surface-leaves-a-stale-e2e-and-a-dead-layout-key]], one more hiding
place: **the exclusion citation**. Add it to the retirement checklist.

**The same shape without an exclusion**: planninq's `create-a-label`,
`rename-and-recolor-propagate-by-reference` and `delete-a-used-label` each
close on a clause about a task-card label chip and a board label filter.
`task.labels` is read in exactly ONE place in that frontend, the admin settings
list. `TaskCard.vue` has no label chip; `ProjectBoard.vue` has no filter. The
tests assert on the settings page because the board has nothing to assert
against.

⚠️ **So "uncovered" is three different problems, and only one is a test to
write:** the test is missing, the test tier is wrong, or THE FEATURE IS NOT
THERE. Check `grep -rl 'class <Impl>' <app>/lib` before writing a test for a
scenario — you may be writing a test for something nobody built.

Related: [[a-gate-finding-is-a-question-not-an-instruction]].
