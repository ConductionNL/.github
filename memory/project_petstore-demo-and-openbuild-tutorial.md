---
name: petstore-demo-and-openbuild-tutorial
description: "Pet Store rich demo app in OpenBuild + standalone \"Build a Nextcloud app with OpenBuild\" tutorial covering A-H; treat gaps as opsx loops"
metadata:
  node_type: memory
  type: project
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: hub_programmes
  visibility: public
---

**Goal (persistent /goal hook):** build a rich, fully-working Pet Store demo app in OpenBuild covering A-H, use ALL widgets, then write a standalone academy tutorial + refresh widget screenshots + update the OpenBuild walkthrough. Gaps in OpenBuild → build via OpenSpec loops. Domain = Pet Store + medical (vet) layer.

**Build artifacts (scratchpad, re-runnable after env resets):** `seed_petstore.py` (schemas+relations+rich data), `fix_collisions.py` (order→4310/category→4306 slug-collision fix), `photos.py` (same-origin pet photos), `build_manifest.py` (full v1 manifest: 10 pages, 14 dashboard widgets), `calendar_leaf.py` (vet visits → linked Calendar events).

**Key facts:**
- App slug `pet-store`, Application OR uuid `3dc84462-0ac3-4538-a294-8b68ceb77bb0`, production register `openbuild-pet-store-production` (id 2411), prod version `026a5525-a7e8-4064-83cf-98ad433df2fa`. Schemas: category=4306, tag=4307, owner=4308, pet=4309, order=4310, visit=4311, medicalRecord=4312.
- **Slug collisions:** `order`→global shillinq Order(1585), `category`→global Category(427) resolve by lower(slug). Reference these by numeric schema id (4310/4306) in manifest + seed, not slug. pet/owner/visit/tag/medicalRecord slugs are unique.
- Manifest written via `PUT /apps/openbuild/api/applications/pet-store/manifest` body `{manifest:...}`. v1 widget shape `{id,type,title,showTitle,content}` + layout `{id,widgetId,gridX/Y,gridWidth/Height}`. Chart category mode needs `dataSource.groupBy:{field,metric,sort,limit}` (not bucket). Stat sum hits `/api/objects/aggregations/{reg}/{schema}/value?metric=sum&field=`.
- **CSP blocks external images** (`img-src 'self' data: blob:`). Pet photos uploaded to NC Files `/petstore/`, referenced same-origin `/remote.php/dav/files/admin/...`; dashboard hero `/remote.php/dav/files/admin/petstore-hero.jpg`.
- App icon: upload SVG via `POST /api/objects/openbuild/application/{uuid}/files` JSON `{name,content}` (raw string, NOT multipart), then PATCH `{icon:{ref},iconDark:{ref}}`; served at `/apps/openbuild/icons/{slug}.svg`. Paw = MDI paw, cobalt #21468B / white.
- **Calendar leaf (G):** `POST /api/objects/{reg}/{schema}/{id}/events` body `{summary,dtstart,dtend,location,description}` creates+links a VEVENT; surfaces under `/relations` events group + NC Calendar.
- **LaunchPad widget (E):** add via dashboard menu → Add custom widget → Object list; register/schema are searchable selects. Column-edit UI did NOT persist — set columns via SQL `UPDATE oc_launchpad_widget_placements SET content=... WHERE id=`. Pet widget id=291.

**Phase status:** Phase1 DONE — app+7 schemas+relations+rich seed, manifest dashboard (14 widgets all render), index pages, detail page (header+data+files+related), paw icon (A/D), LaunchPad widget (E), Calendar leaf (G), D=version-lifecycle (built+merged earlier). Deferred to **Phase2 opsx loops**: F=[[nc-unified-search-magic-table-gap]] (chunked multi-schema search), C=vet group-scoped menus/objects+vet dashboard (needs runtime.user injection in openbuild), H=Files widget bind to object folder (backend unblocked by [[magicmapper-rbac-arg-bug]]), related-resolution=runtime detail Related widget renders empty (deployed nc-vue drift; /used has data). **Phase3:** standalone academy tutorial (conduction-website) + refresh openbuild-docs widget screenshots with rich pet data + update OpenBuild walkthrough.

**Phase 2 progress (opsx loops; canonical repos = Codeberg, fleet GitHub repos are ARCHIVED):**
- **F (unified search)** — openregister Codeberg **PR #228** `feat/unified-search-magic-tables` (spec-only: register-resolution + UNION column-cap→sequential fallback + search-index for scale). Performant fix needs a search index (magic tables have ~43 cols each; UNION superset > PG 1664). Did NOT ship a live hack (would make every top-bar search scan 1100+ tables).
- **openregister MagicMapper RBAC-arg fix** — Codeberg **PR #227** `fix/magicmapper-rbac-files-arg` (code + regression test, phpcs-clean, unit test passes on php:8.3). [[magicmapper-rbac-arg-bug]]
- **C (vet permissions)** — RBAC layer DONE+verified LIVE: NC group `vets`, users `vetuser`/`petstaff` (pw `PetStore2026!`), `medicalRecord`(4312) `authorization.read/create/update/delete=["vets"]` → vetuser reads 5 medical, petstaff 0, admin bypass. Menu-filtering+vet-dashboard = openbuild spec: branch `feat/runtime-group-scoped-access` PUSHED to Codeberg openbuild; **PR PENDING** (Codeberg 429 rate-limit: 11 PRs/30min). CnAppNav already filters by `permission`; gap = runtime never injects user groups.
- **H + related-widget** — nc-vue spec authored in scratchpad `ncvue-detail-spec/` (capability `manifest-detail-related-and-aggregates`): object-bound files widget + related widget renders non-empty groups. NOT yet cloned/committed/PR'd (nc-vue branches off **beta**). Files widget object-bind unblocked by the MagicMapper fix.

**Codeberg push pattern:** origin=codeberg.org/Conduction/{repo}; token `~/.codeberg-token` (clone `https://$TOKEN@codeberg.org/...`); PR via Forgejo API `POST /api/v1/repos/Conduction/{repo}/pulls` (token header). Submodules → clone fresh (don't worktree). Rate limit ~11 issues+PRs/30min.

**Phase 3 progress:**
- **Tutorial WRITTEN** (not yet committed): `conduction-website/academy/2026-06-27-build-a-nextcloud-app-with-openbuild/index.mdx` (standalone, no series; the no-code OpenBuild path complementing the code-path `build-an-app-tutorial` series). Covers A-H in 9 steps; voice-swept (0 em-dashes, sentence-case headings); embeds 3 real screenshots in `images/` (dashboard/pets-index/pet-detail). conduction-website origin=Codeberg, branch development. Format from hydra `.claude/skills/tutorial-write/SKILL.md` + references/. NOT committed (Codeberg rate-limit + submodule → clone+PR later).
- **REMAINING Phase 3:** (1) refresh openbuild-docs `docs/widgets.md` screenshots — replace modal shots with rendered-widget shots using rich pet data (openbuild-docs repo, documentation branch per [[docs-deploy-documentation-branch]]); (2) update the OpenBuild in-app walkthrough (the "Welcome to OpenBuild" 5-step tour, openbuild src) to match the pet-store flow.

**ALL PRs CREATED (Codeberg):** openregister **#227** (MagicMapper fix, code+test) · openregister **#228** (F unified-search spec) · openbuild **#86** (C group-scoped-access spec) · nc-vue **#58** (H/related detail-page-object-widgets spec, base=beta) · conduction-website **#24** (the A-H tutorial). All target development except nc-vue→beta.

**Phase 3 remaining items DONE as local edits (blocked only by Codeberg outage for push/PR/build):**
- **Widget screenshots refreshed**: replaced gauge-widget.png, object-data-widget.png, object-widgets-on-page.png in openbuild `docs/static/screenshots/widgets/` with live pet-store captures (gauge 2/10 20%, Rex data grid, Rex detail page). **Committed** in clone `scratchpad/ob-clone` branch `docs/refresh-widget-screenshots` (off `documentation` branch, commit b7e07e00) — PUSH+PR PENDING (codeberg DNS down). Base = `documentation`.
- **Walkthrough updated**: edited openbuild `src/manifest.json` `walkthrough.tours[0].steps` (5 steps) — welcome now frames building a real app (Pet Store: schemas/pages/dashboard), `done` points to the academy OpenBuild tutorial, all em-dashes removed. JSON validated. EDIT is in the BIND-MOUNT `apps-extra/openbuild/src/manifest.json` (submodule @ f91c11a, older than dev e6e1bd4) — needs: apply same 5 body edits to a branch off openbuild `development`, build, deploy to custom_apps, commit+PR. PENDING (codeberg down + build).

**CODEBERG/network was DOWN again at end of session** (DNS fail for codeberg.org). When restored: push `docs/refresh-widget-screenshots` + PR to documentation; commit+build+PR the walkthrough manifest.json change to development.

The whole program (A-H build + tutorial) is functionally complete and verified live; outstanding = the 4 spec PRs' implementations (follow-up by design) + 2 network-blocked pushes/PRs + 1 openbuild build/deploy.

**Uncommitted (bind-mount, deployed/live):** openregister MagicMapper RBAC-arg fix is live in the bind-mount (keep — functionality depends on it); also reverted a search fallback experiment there. [[or-app-register-config-and-magic-tables]] [[launchpad-openbuild-widget-parity]]
