---
name: openbuilt-to-openbuild-rename
description: "2026-05-29 the openbuilt app was renamed to openbuild everywhere (code, id, dir, register, Codeberg repo, cross-fleet refs)"
metadata:
  node_type: memory
  type: project
  originSessionId: 958c898b-a2e5-4569-9bce-a8c9971dd797
  hub: hub_programmes
  visibility: public
---

2026-05-29: renamed the app **openbuilt → openbuild** (display OpenBuilt → OpenBuild, namespace `OCA\OpenBuild`, app id `openbuild`, URLs `/apps/openbuild/`). Token map covered FIVE casings: openbuilt/OpenBuilt/OPENBUILT/openBuilt/Openbuilt → openbuild/... All edits via Edit/Write tool (no scripting, per project rule); git mv for file/dir renames.

Done:
- App source: ~575 files content + 25 files + 47 openspec dirs renamed; version bumped 0.3.8→0.3.9 (cache-bust). `git grep -i openbuilt` empty. composer dump-autoload + php -l + `npm run build` (emits openbuild-main.js/openbuild-settings.js) + vitest 514/516 pass.
- Host dir `apps-extra/openbuilt` → `apps-extra/openbuild` (own nested git repo, not a parent submodule).
- Deployed + enabled in dev container (`occ app:enable openbuild`, v0.3.9), browser-smoke-tested at /apps/openbuild/. Required clearing stale openbuilt refs to unblock occ — see [[nc-app-rename-checklist]].
- OR data: new `openbuild` register imported by repair step; deleted 27 orphaned `openbuilt`/`openbuilt-*` registers (empty shells, 0 objects/schemas).
- Codeberg repo renamed `Conduction/openbuilt` → `Conduction/openbuild` (Forgejo API PATCH, old name auto-redirects); `origin` updated. **DNS (openbuild.conduction.nl) = user handles.**
- Cross-fleet refs renamed (all comments/docs/test-data, no functional couplings): openregister (32 files), nextcloud-vue example usage (24), conduction-website marketing + 2 mdx git-mv + apps-catalog.js, design-system PlatformOverview + apps-registry.js, fleet phpcs.xml/phpstan.neon comments, nextcloud-app-template, hydra journeydoc-init, COVERAGE-FLEET.md, etc.

NOT done / open:
- Nothing committed or pushed (any repo). Many working trees dirty. design-system + nextcloud-vue CLAUDE.md want commit+push to main per-task — held off pending user.
- DNS re-point (user).
- `.claude/worktrees/` copies (other branches' WIP) still say openbuilt — will resolve on their own rebase/merge.
- Pre-existing (NOT rename-caused), flagged not fixed: openbuild src/manifest.json fails ADR-024 schema (/menu/section enum + /pages additional-props) on HEAD; decidesk `registerRepairStep()` undefined on NC32; ApplicationManifestTab "tab" kind needs nc-vue #459 ([[adr036-kind-agnostic-slot-resolver]]).
