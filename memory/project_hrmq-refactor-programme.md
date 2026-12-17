---
name: hrmq-refactor-programme
description: "The hrmq IA/access/tenancy refactoring programme started 2026-08-19 — scope, the decisions already taken, the branch layout, and the subagent workflow being used"
metadata:
  node_type: memory
  type: project
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-19T10:47:33.541Z
  hub: hub_programmes
  visibility: public
---

Started **2026-08-19** from an audit of `localhost:8080/apps/hrmq`. Full analysis + plan lives in an
Artifact: <https://claude.ai/code/artifact/708b9f91-1f4d-4362-8530-8646c83ae2b5> (sections §00–§14).

## What the audit found

11 top-level menu groups, 64 entries, 113 pages, 55 schemas. Most of the growth is not features:

- **18 index pages over 6 schemas are one query rendered per role** (`MijnUren` / `Timesheets` /
  `TimesheetApproval` / `TeamUrengoedkeuring`), because row-level RBAC was never configured.
- **0 of 64 menu entries declare `permission`; 0 of 55 schemas declare `authorization`.** hrmq's
  `App.vue` never passes the `permissions` prop, and an empty OR authorization block is default-OPEN
  → every authenticated user can read every payslip, BSN and garnishment over the REST API.
  See [[or-empty-authorization-block-is-open-omission-closes]].
- **The tenant boundary is a URL parameter.** One unfiltered call returned all 16 employees across
  4 administrations; 4 employees carry no `administrationId` at all.
- **hrmq's own ADR-001 froze 8 menus in May 2026 and was never implemented** — its source doc was
  cited at `/tmp/ia-procest-hrmq.md`, which no longer exists.
- 🔴 **LIVE P0: `@workspace.activeAdministrationId?` reaches the API UNSUBSTITUTED**, so 44 filter
  clauses match nothing and the primary index pages render "No items found" while data exists.
  Deployed bundle predates the manifest by 4h and was built against the wrong nc-vue.

## Decisions taken (all six settled)

1. **Tenancy → OpenRegister `Organisation`, as a fleet programme with shillinq** — not an hrmq-local
   fix. 🔑 **Stacking is a GRAPH and `Organisation.parent` is a single string**: an administration
   sits under an ownership stack (holding → werkmaatschappij) AND a service stack (accountant → book)
   simultaneously, and they move independently. **Per-tenant app config has NO home today** —
   `getOrganisationSettingsOnly()` returns only `default_organisation` +
   `auto_create_default_organisation`, i.e. settings *about* organisations, not *of* one.
   Recommended shape: OR owns identity/membership/authorization, the leaf app keeps a small
   tenant-profile schema `$ref`'d to it (`loonheffingennummer` is an hrmq fact, not a tenancy fact).
2. **"My HR" survives as a menu group**; the 9 duplicate pages behind it do not.
3. **English goes ALL THE WAY** — schemas, properties, enums, routes, page ids. Rule:
   *a Dutch PROPER NOUN stays (WNT, WKR, BSN, KvK, ABP, UWV); a Dutch COMMON NOUN translates, even
   for a Dutch-only thing.* Wire names live in the adapter only.
4. **AOR confidentiality register STOPPED** (not deferred) — OpenRegister owns tiering
   (`GdprEntity` pii/sensitive_pii/business_data + `PropertyRbacHandler`). F-010 retention left
   explicitly UNDECIDED, because a statutory retention *period* may be hrmq domain knowledge where a
   *tier* is not.
5. **Document templates → DocuDesk** — already fleet policy; hrmq is a NAMED violator in ADR-075's
   own list (raw FQCN container-get of `OCA\DocuDesk\Service\DocumentService`). hrmq never built a
   template store, so only the resolution mechanism and the navigation are wrong.
6. **Navigation budget → ADR-097 + gate-65** (see below).

## Branches (hrmq, none pushed as of 2026-08-19)

| Branch | Content |
| --- | --- |
| `feat/absence-rate-partial-recovery` | `SickLeaveCase.absenceProgression` + `AbsenceRateService` + Work-resumption widget. 14 tests, suite 1102 green |
| `docs/stop-aor-confidentiality-register` | F-009 stopped in all three artefacts |
| `spec/hrmq-refactor-wave-1` | branched off absence-rate; wave-1 OpenSpec artifacts |

hydra: `docs/adr-097-navigation-budget` — **ADR-097 navigation budget** + **ADR-079 Decision 5**.

## ADR-097 (new, hydra) — the nuances that matter

6 max / 4 target top-level `section: "main"` entries, on the **EFFECTIVE** manifest.
**Dashboard and ONE personal surface are EXEMPT** — a budget counting them is unmeetable, and an
unmeetable rule gets met by folding domains into "Overig". The personal exemption is **conditional**:
it must route to a caller-scoped `type: "dashboard"` page AND carry children; an entry claiming the
exemption that the gate cannot verify is **counted** (fail-safe direction).
🔑 **A top-level entry names a DOMAIN — not a role, record type, lifecycle stage or single tool.**
That is the clause that survives the count: hrmq's three unauthorised groups were exactly one of each
(`Uren`, `Planning`, `Simuleer loonstrook`). gate-65 is a **RATCHET**, census committed as its floor,
count emitted on every run.

**Fleet census 2026-08-19 — 10 of 18 apps exceed 6** (main-section top-level, captions excluded):
pipelinq 22 · scholiq 21 · softwarecatalog 17 · procest 17 · shillinq 16 · hrmq 11 · hermiq 10 ·
docudesk 9 · openconnector 8 · openregister 7 || larpingapp/portaliq/decidesk 5 · opencatalogi 4 ·
zaakafhandelapp/openbuild 3 · doriath 2 · launchpad 1.
⚠️ **hrmq is the MEDIAN, not the outlier.** shillinq (122 entries / 228 pages) and scholiq (92 / 275)
are probably the role-lens problem at larger size — **measure them for duplication BEFORE regrouping
their menus**, or the regrouping gets redone.
⚠️ **gate-63 only catches a page NAMED "settings"**, so `Configuratie` / `Administration` /
`Templates` all sail past it — hence ADR-079 D5.

## Workflow in use

**Sonnet subagents FF the specs → I judge and revise → Sonnet subagents apply/verify/archive.**
Waves of ≤4. **Subagents do NO git operations and write only inside their own
`openspec/changes/<name>/`.** Shared evidence brief lives in the session scratchpad
(`wave1-brief.md`) so four prompts stay consistent and cheap.

Wave 1: `hrmq-boot-integrity` (P0 unblocker) · `hrmq-manifest-fragment-pipeline` (supersedes
`hrmq-ia-navigation-alignment`) · `hrmq-asset-fleet-merge` (Vehicle→Asset, all 4 tables empty) ·
`hrmq-dashboard-steering-indicators` (15 widgets → 6).

⚠️ Wave-1 applies **collide on `src/manifest.json`** (pipeline, asset-merge, dashboard all touch it)
— sequence them or use worktrees. Spec-writing is safe in parallel; applying is not.

⚠️ **Two of hrmq's six PHP gates cannot run in this checkout** →
[[quality-gates-cannot-run-vendor-root-owned]].


## Session state, 2026-08-19 (after a laptop hard-reset mid-run)

**⚠️ HANDBACK — two apps are DISABLED on the shared :8080 instance, by me, deliberately.**
`scholiq` (files 0.3.0 vs installed 0.2.13) and `decidesk` (0.4.7 vs 0.4.6) both had a version
mismatch under the bind mount, which set `needsDbUpgrade: true` and **503'd the entire instance for
every app**. Disabling them is reversible and touches no code or data; running `occ upgrade` would
have applied another agent's half-finished `scholiq`→`learniq` rename fleet-wide. Their owners
re-enable with `occ app:enable <app> && occ upgrade`.

**Merged:** hydra PR 597 — ADR-097 navigation budget + ADR-079 Decision 5. Verified on
`development` by fetching both files with `?ref=development`.

**Filed:** ConductionNL/openregister#2579 — `getSchemaObject()` drops every JSON Schema composition
keyword, so no leaf app can express a conditional-required or a discriminated union.

**hrmq PRs open:** #101 absence-rate · #102 AOR-docs · #103 wave-1 (specs + asset merge, stacked
on #101).

🔑 **`quality / E2E Tests (Playwright)` RUNS ON EVERY PR** against a fresh instance seeded by
`tests/e2e/ci-seed.sh`. The suite **refuses to run against :8080 by design** (`tests/e2e/base-url.ts`
FORBIDDEN_HOSTS) because its specs create and delete OpenRegister objects. CI is the e2e vehicle;
do not try to point it at the shared container.

⚠️ **`php` on PATH is a docker wrapper (`php:8.3-cli`) whose image can vanish; `/usr/bin/php` is
8.2 and fails composer's platform check.** Run PHP inside the container instead:
`docker exec -u www-data -w /var/www/html/custom_apps/hrmq nextcloud php vendor/bin/<tool>`.

🔴 **phpmd is a REAL CI gate and this programme failed it twice.** Both times the honest fix was a
class split, not a baseline: `AbsenceProgression` out of `AbsenceRateService`, `AssetDialectMapper`
out of `AssetDialectMigrationService`. Thresholds: CC 10 (inclusive), NPath 200, class complexity
50. Run it locally against a sibling's copy of the shared ruleset — see
[[quality-gates-cannot-run-vendor-root-owned]].
