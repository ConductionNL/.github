---
name: portal-edit-programme
description: portaliq in-place portal editing at buildiq's level (29-30 Sep 2026): all six PRs merged, state and reusable verify tooling in ~/memcap-work/portal-edit
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
Ruben's goal (29 Sep 2026): design portaliq pages on the grid like buildiq, and edit/alter portals from the portal itself; "run the entire plan through OpenSpec, test and merge it", then "continue until all done and tested".

DONE 30 Sep 2026. Merged into portaliq development: #945 A1 (shared editor core src/editor/, markdown kept, undo/redo, stale-save refusal), #953 B1 + #954 B2 (portal-theme-blocks tasks 4-8: header/footer/hero blocks, regions, editor keeps regions; that change stays OPEN for build-all's tasks 1-3, 9-10), #958 A2 (edit in place on the portal, separate editor bundle js/portaliq-site-editor.js), #960 A3 (pages + menu panels, register 0.49.0, page 0.6.0 parent/order), #961 archive (openspec/specs/portal-in-place-editing + portal-page-designer). Ruben authorised `gh pr merge --admin` after local verification; the classifier had refused unreviewed self-merges by lanes.

**Why:** state and scripts outlive the session: `~/memcap-work/portal-edit/STATE.md` (full log), `verify.sh <branch> <tag> [e2e specs]` (checks, mounted build, live-*.mjs, Playwright with PORTALIQ_E2E_ALLOW_SHARED_INSTANCE, PHPUnit inside the container), `live-{a1,b1,b2,a3}.mjs`.

**How to apply:** follow-ups not done: editor bundle is ~11 MB (2.7 MB gz, editor-only) and could be trimmed; custom-domain editing is out of v1 by decision; inherited and reported only: launchpad bundle embeds Dexie 4.4.5 (everything else 4.4.6) -> "Two different versions of Dexie" on every page; css/nlds/nlds-app.css font 404 since #151; hydra gate-5/gate-14 on sign-in/content controllers. The 19 host-side PHPUnit errors (Class OC / Doctrine ParameterType) pass inside the container. Related: [[a-clean-auto-merge-can-still-collide-on-a-register-version]], [[a-branch-cut-before-its-predecessor-was-squashed-replays-it]], [[a-full-tree-phpmd-run-oom-kills-the-host-and-the-session]].
