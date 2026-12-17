---
name: decidiq-debt-programme
description: "Programme started 2026-09-11 to clear all decidiq debt, cover all 920 uncovered scenarios with Playwright E2E, rewrite copy in all languages, then repeat for the fleet; tracked in decidiq#1277"
metadata:
  node_type: memory
  type: project
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-11T04:39:23.113Z
  hub: hub_programmes
  visibility: public
---

**Tracking issue: ConductionNL/decidiq#1277.** Scoped by Ruben on 2026-09-11 via questions:
- debt: **decidiq first, then the whole fleet** (21 core apps)
- E2E: **all 920 uncovered scenarios**, batched by capability, real tests only (unbuilt behaviour is reported, never faked)
- copy: **everything, all 26 languages**, via the writing skill (voice.md section 8)
- disk: whole merged clones in `~/memcap-work` may be deleted (clean, pushed, idle)
- admin squash-merge into `development` is authorised for this programme

**Baseline** (decidiq `development` 9229a7ff): CI green; hidden debt was 30 skipped unit tests (22 broken), 121 PHPCS warnings, 33 global Psalm suppressions hiding ~40 real type errors, 248 eslint warnings + 213 baselined, 920 scenarios without `@e2e`, ~1,300 em-dashes in user-facing text, 18 MiB bundle.

**Done by 2026-09-11:** #1271 (property rule on isPublished), #1273 (schema blocks replace the register block and deny omitted verbs; 14 opened, 4 kept closed; E2E proof), #1274 (22 tests revived, skips 30 to 8).

**Deadline:** gate 23 (`StateMachineValidator`) becomes BLOCKING **2026-10-03 00:00 UTC**.

**Why:** Ruben wants a verifiably clean app, not green CI over waivers and skips.
**How to apply:** check #1277's comments for batch status before starting any decidiq work; each agent comments its results there instead of editing the body. Workstreams W1a PHP, W1b frontend, W1c specs/gates/issues, W2 E2E batches, W3 copy, W4 decisions, W5 fleet.

Related: [[global-git-identity-is-the-release-bot]] · [[or-property-authorization-exempts-superusers]]

## PAUSED 2026-09-11: Ruben re-prioritised dossiq

Handover recorded in decidiq#1277 (comment "Programme paused 2026-09-11"). Merged before pausing: #1271, #1273, #1274, #1278, #1280, #1267, #1284 (gate 23 DESIGN only), #1285. Skips fell 30 to 8; gate 46 29 to 0; gate 112 to 0.

⏰ **Gate 23 still blocks decidiq from 2026-10-03** and only the design is merged (`process-templates-as-lifecycle-policies`). That is the one dated item; everything else can wait.

Decided but unstarted (options researched, choices recorded in #1277): SCOPE_MAP removal, #391 voting-round subject link, participant spec split, gate 68 index pages, axe-core plus upstream nc-vue fixes, publication-date property rule, ConsultationReaction `_rbac:false` write path, proxy/revokeProxy membership check, and the body-members-only READ policy (the largest).
