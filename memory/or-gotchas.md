---
name: or-gotchas
description: "OpenRegister behaviour and traps: schemas, registers, objects, imports, relations, search, RBAC"
metadata:
  type: reference
  node_type: hub
  visibility: public
---
# OpenRegister gotchas (topic file)

**Belongs here:** how OpenRegister actually behaves, including its import, schema and query quirks.
**Not here:** nc-vue, hydra and Nextcloud platform behaviour → [[hub_platform]]; UI rendering → [[hub_ui-layer-traps]]

## From the MEMORY.md index (moved 2026-10-15)
- 🔴🔥**A SCHEMA FRAGMENT WITHOUT A `slug` IS REJECTED AND THE APP'S RE-IMPORT SAYS SUCCESS**: pipelinq, 16 of 131 schemas dark 9 days, response counted arrivals not `failed.schemas` → [slugless-fragment](reference_a-schema-fragment-without-a-slug-is-rejected-and-the-reimport-says-success.md) (+ sequel: OR's own `export` verb failed OR's import, ~280 schemas). 🔑grep log for `PARTIAL IMPORT`; verify keys with `occ config:app:get`, not the settings endpoint.
- 🔴**`_rbac:false` WRITES ON A PUBLIC PATH SLIPPED PAST ME** (pipelinq#2169, 06 Oct) → [rbac-false-writes](reference_grep-a-public-path-pr-for-rbac-false-writes-before-merging.md). 🔑grep the diff for `_rbac` before merging.

> Split out of MEMORY.md 2026-07-23 to keep the index under its read limit.

- 🔌 [OR DBAL external-register wiring](reference_or-dbal-external-register-wiring.md) — DB source→introspect→virtual register; `docker network connect` first · 🔥 [ORPHANED CAPABILITY=fleet defect class](reference_orphaned-capability-defect-class.md) — **Spec-says-done ≠ feature runs** (gates 56/57).
- 🔥 [OR custom-scope veto AFTER default-open grant = DEAD](reference_or-custom-scope-veto-ordering.md) — or#2025 · 🔥🔥 [hydra gate runner reported PASS WITHOUT RUNNING](reference_hydra-gate-runner-aborted-on-unset-pr-body.md) — hydra#116. 🔑 verify your verifier.
- ⚠️ OR annotation traps → [placement: two mechanisms](reference_or-annotation-placement-two-mechanisms.md) · [lifecycle dialect drift IGNORED](reference_or-lifecycle-dialect-drift-silently-ignored.md) (canonical `initial`) · 🔥🔥 [writeOnly boundary](reference_or-writeonly-render-boundary.md) — only `_render:false` preserves a secret (or#460/#462) · 🔒 [Fleet MCP adoption](reference_fleet-mcp-adoption-lessons.md).
- 🔥 [OR findAll()=ONE $config array + TEST-FAKE DRIFT](reference_or-objectservice-findall-signature-and-fake-drift.md) — fakes OLD sig→green but prod dead · ⚡ OR perf N+1 [bare-UUID](reference_or-magic-table-scan-n1.md)·[tableExists](reference_or-tableexists-and-bare-uuid-n1.md)·[1000-IN() cap](reference_nc-in-list-1000-and-uncovered-find.md) (`findMultipleOptimized` NO RBAC).
- 🔥 [MDM trust=OpenRegister NOT Doriath](reference_or-mdm-trust-and-repair-step-writes.md)·[searchObjectsBySlug returns OBJECTS keyed `id`](reference_or-searchobjectsbyslug-returns-objects.md)·[missing hydrate()→dataloss](reference_or-entity-missing-hydrate-silent-dataloss.md)·[SystemOperationContext](reference_or-system-operation-context.md)·[stale checkouts=FAKE wip](reference_stale-local-checkouts-fake-wip.md).
- 🔴🔥**PROPERTY `authorization` CANNOT REFUSE A SUPERUSER, AND `"update": []` MEANS OPEN**: two unconditional admin bypasses in `PropertyRbacHandler`, so no field can be declared flow-owned → [property-rbac-superuser](reference_or-property-authorization-exempts-superusers.md) (or#3596). 🔑a property rule only bites principals the REGISTER already grants `update` — read that row first or the rule guards nobody; a property change needs NO version bump (`schemaContentDiffers`), a register-row change does.


## Moved from MEMORY.md 2026-07-28 (index size)

- 🔥🔥 [OR findAll: `limit=>0`=ZERO rows · dot-path filters match NOTHING](reference_or-findall-limit-zero-and-nested-filters.md) — 🔑 mocks more-permissive-than-reality. · ⏳ [07-23/24 deep-dives](active-archive.md#2026-07-24--completed-07-2324-market-deep-dives-moved-out-of-memorymd)
- 🔥🔥 [`class_exists` guard in `register()` SILENTLY disables the feature](reference_classexists-guard-at-register-silently-disables-features.md) — sibling app not loaded YET ⇒ FALSE on a healthy instance (oc flow nodes 10→12, oc#1076). 🔑 `::class`=string + lazy listeners ⇒ guard buys nothing. Unit tests CANNOT see it (or#2177/#2178).
- 🔥🔥 [OR `find(id, register:, schema:)` args DON'T scope uuids → hermiq claimed EVERY OR flow](reference_or-find-register-schema-args-do-not-scope.md) — first-non-null registry; only live Playwright caught it (or#2161, hermiq#53). 🔑 9 apps ship slug `flow` — resolve via the REGISTER.
- 🔥 [OR TWO AVG-erase paths GUARDED vs UNGUARDED](reference_or-dsar-two-erase-paths-guarded-vs-unguarded.md) · 🔥🔥 [AppHost Bootstrap load-order killed ALL doriath listeners](reference_apphost-bootstrap-load-order-kills-listeners.md).

## 🔥🔥 A `translatable: true` field read OFF the HTTP path becomes the string "Array" (2026-08-09)

**Every rule name docudesk's policy matcher produced was the literal string
`"Array"`.** `primaryName` is `translatable: true`, so **OpenRegister stores a
language MAP**. The HTTP path resolves it through `TranslationHandler` — but
`PolicyMatchService` called **`searchObjectsBySlug()` directly**, bypassing the
handler, and then `(string)` cast the array. PHP renders that as `"Array"`.

🔑 **Pre-existing and invisible**: it was only found because an unrelated fix
(mapping `PolicyRejectedException` to 403 instead of 500) started *returning* a
rule name at all. Before that the corrupt value was never on the wire.

⚠️ It also silently corrupts the `ruleName` that the
`anonymisation-prohibition-gate` spec **requires** on the anonymise 422 body —
so a required disclosure field was shipping as `"Array"`.

🔑 **Rule: any `translatable: true` property read through a direct
`searchObjects*`/mapper call must be resolved explicitly.** Only the HTTP path
applies `TranslationHandler`. A `(string)` cast on a language map fails silently
and looks like a value.

⚠️ Related, same session: **OpenRegister is self-contradictory about archival
status** — its docblock and exception `code` say **403**, while its own
`HandlesExceptionsTrait` maps the same condition to **405**. There is no single
upstream contract to defer to; docudesk chose **409** for a delete forbidden by
`x-openregister-archival` (P10Y) and said so.

⚠️ And two **canonical** specs directly contradict each other on the prohibition
path: `consent-management` says *throw and create nothing*;
`entity-publication-policies` ("Prohibition match short-circuits") says *create a
record with `consentStatus: anonymized`*. **A product decision, not a test bug** —
assert the shipped behaviour and record the conflict rather than picking a side.

## ⚠️🔥 OR's enum validation message DROPS ITS OWN ENUM (2026-08-10)

`Property 'trigger.type' should be one of: , but is 'event'` — **the allowed
list comes back EMPTY** while the enum sits right there in the schema. Every
enum mismatch therefore becomes a round of guessing, and on a ~35-minute CI
cycle that is expensive.

🔑 **Read the constraints off the register JSON** (`lib/Settings/register.d/*.json`)
rather than from the error. Real example: `trigger.type` is
`object-created | … | manual` (not `event`), `actions[].type` is
`send-notification | …` (not `notification`), and `condition` must be **omitted**
— OR rejects both `{}` and `null` for object-typed properties.

✅ Counter-example worth keeping: a test helper that **throws with the server's
own message naming the offending property** turned three failures into three
precise causes, instead of a 30-second timeout on a row that never appeared.

## 🔥🔥 A schema under `components.<Name>` instead of `components.schemas.<Name>` is NEVER IMPORTED

Measured 2026-08-10 on shillinq. `lib/Settings/shillinq_register.json` carries
**101 schemas correctly under `components.schemas`** and **23 schema-shaped
objects sitting DIRECTLY under `components.`** — `ARInvoice`, `APInvoice`,
`CustomerMaster`, `DunningRecord`, `Location`, `InventoryStock`, `Grant`,
`SisaReport`, `AuditDocument`, `ManagementLetter`, …

Verified at the source, not inferred: OpenRegister's
`lib/Service/Configuration/ImportHandler.php` iterates
**`$data['components']['schemas']`** (line ~2100) and reads nothing else under
`components` except `registers` and `workflows`. So those 23 are **invisible to
the importer** — they are not "misplaced but still loaded", they were never
loaded at all.

🔑🔥 **Nothing reports this.** The JSON is valid, the file parses, the register
imports "successfully", and the missing schemas surface only as second-order
weirdness: a `$ref` that "resolves to nothing" (this is why gate-54 reported
`Location` unresolvable), an endpoint that 404s, a seed that will not import.

🔑 Symptom to recognise: **an entity you can see in the register JSON but cannot
find in the instance.** Check the key path before debugging anything else —
`jq '.components | keys'` should show only `schemas`, `registers`, `workflows`.

⚠️ Same family as [[or-metadata-filters-must-be-nested-under-self]]:
a key at the wrong LEVEL is silently ignored rather than rejected, so the
mistake reads as "configured" and behaves as "absent".

Related: the ADR-037 merge CONCATENATES `required` across fragments, so two
fragments declaring one schema key produce an unsatisfiable union — 47
conflicting / 16 duplicate on shillinq, now caught by `check:fragment-required`.

## 🔥🔥 `method_exists()` is FALSE for an ObjectEntity getter — and `(array)` on one yields MANGLED keys

Two PHP-level traps that bit shillinq repeatedly on 2026-08-10, both about
treating an `ObjectEntity` as an ordinary object. Verified: `lib/Db/ObjectEntity.php`
declares **no `getSchema()` at all** (`grep -c` = 0) and `class ObjectEntity
extends Entity` — Nextcloud's `Entity` serves getters through magic `__call`.

**1. `method_exists($entity, 'getSchema')` returns FALSE while `$entity->getSchema()`
works perfectly.** `method_exists()` sees declared methods only; it cannot see
`__call`. shillinq's `ListenerSchemaResolver` guarded on it and therefore
returned `''` for **every** entity — leaving **13 listeners inert**, for a second
and undocumented reason on top of a separate registration bug.
🔑 Use `is_callable()`, or just call it. Never `method_exists()` on an NC `Entity`
accessor. This applies to EVERY app in the fleet, not just shillinq.

**2. `(array) $objectEntity` produces PRIVATE-mangled keys**, i.e.
`"\0ClassName\0state"`, not `"state"`. So `((array) $found[0])['state']` is
silently null and a genuinely-open period answered **409**. 🔑 Use the entity's
own accessors or `jsonSerialize()`; a `(array)` cast on any object with private
properties is a footgun, and PHP gives you no warning.

⚠️ Same session, same family: `is_array()` applied to `find()`, which returns
`?ObjectEntity` — 404 for every record that exists, and 404 where a submitted
return owed 409.

🔑🔥 The shared shape: **a type check that answers about the WRAPPER rather than
the thing.** Each produced a plausible, quiet wrong answer rather than an error.

⚠️ Also: an FQCN inside a register JSON must be **JSON-escaped** —
`"OCA\\Shillinq\\Lifecycle\\Action\\AppendReopenHistoryAction"`. A single-backslash
version parses to a DIFFERENT string and fails with an identical-looking error.

⚠️ **OR seeds `initialState` only when the caller leaves it empty**, and nothing
consults a transition on a direct write — so `POST {status: "completed"}` is
persisted exactly as sent. A perfectly-wired transition guard changes nothing on
that path; use OR's pre-save veto (→ 422) instead.

## 🔥🔥 A post-migration RepairStep only runs when `<version>` CHANGES

shillinq's rename repair, 2026-08-10. Nextcloud executes registered
post-migration steps **only on a version change**, so shipping a repair step
under an unchanged `appinfo/info.xml` `<version>` registers a migration that
**never runs** — and the install looks fine, because nothing failed. The bump
(0.9.23 → 0.9.24) is load-bearing, not bookkeeping.

🔑 A data migration has two ways to be absent: not written, and **written but
never triggered**. Only the first is obvious.

⚠️ **A property rename that leaves the slug unchanged still needs migrating.**
`Budget` and `Requisition` kept their slugs and changed their properties —
and `BudgetBlocker` reads those with `??`, so a half-migrated `Budget` checks
every commitment against a **zero ceiling**. Do not scope a migration by
"which schemas were renamed".

⚠️ Two OR behaviours a rename migration DEPENDS ON, and which must be
**observed on a live instance, never read**: that `saveObject(schema: <new>)`
on an existing uuid **re-points rather than copies** (a copy under a fresh uuid
orphans every child row), and that obsolete columns survive
`syncTableForRegisterSchema`. Both decide whether the migration preserves or
loses data.

🔑 Proof shape that worked: per-property **seed → assert ABSENT under the new
name → migrate → assert PRESENT**, plus planted defects. Of eight planted, the
eighth initially **escaped** because the fixture never actually created the key
collision it claimed to — rewritten until it bit. **A planted defect that does
not fail the suite is testing the fixture, not the code.**

## ⚠️🔥🔥🔥 `$ref` slug resolution is INSTANCE-GLOBAL — another app can hijack your relation

`ImportHandler.php:1486-1492` rewrites `properties.*.$ref` from **slug → integer
schema id** at import (never dereferences it). It checks **`$slugsAndIdsMap`
FIRST**, and that map comes from `SchemaMapper::getSlugToIdMap()`
(`SchemaMapper.php:2144-2157`), which **collapses EVERY schema row on the whole
instance into `slug => id`, last-row-wins.**

🔑🔥 So if any *other* installed app already owns a schema with slug `player`,
your `character.ocName.$ref: "player"` silently resolves to **that foreign
schema's id.** No error. The mapper's own sibling method warns about it at
`SchemaMapper.php:2168-2171`: *"A slug is not unique across apps — the same
`decision` slug can exist in two registers."*
⚠️ The map is snapshotted once (`:2081`) and reused in Pass 2, so it is also
**stale** w.r.t. schemas created in Pass 1.

**Nothing validates that a `$ref` target exists.** An unresolvable slug is left
verbatim as a string; `enforceRefIsStringRecursive` (`SchemaMapper.php:1748-1780`)
only checks the *shape*. `format: uuid` + `$ref` on a `type: string` is the
canonical FK shape and is allowlisted.

## ⚠️🔥🔥 A schema that fails import VANISHES from the register — logged, not raised

`ImportHandler.php:2149-2161` (Pass 1) and `:2244-2255` (Pass 2) catch, log, and
**`continue`**. A schema absent from `schemasMap` is skipped in Pass 2 at
**debug** level (`:2192-2198`), and the register is then created **without that
schema reference** with only a `warning` (`:2288-2298`).

🔑🔥 **A broken schema does not fail the import — it silently drops out of the
register.** Downstream this looks exactly like "that feature was never
configured". Same family as the 72 seed objects failing to import while endpoints
*"return empty collections that look like a working-but-empty install."*

⚠️ Almost every `x-openregister-*` annotation validator is **WARN-ONLY** and
degrades to `logger->warning` (`SchemaMapper.php:1078-1088`) — calculations,
lifecycle, aggregations, quality, dedup, survivorship, merge, notifications,
widgets, archival. **Only** `x-openregister-mcp`, `x-openregister-writeonly-paths`
(deliberately fail-closed) and the handoff-contract binding hard-throw. Unknown
`x-openregister-*` keys are **silently dropped** and merely logged
(`SchemaMapper.php:949-964`).
🔑 So "the schema imported fine" says nothing about whether its annotations
took effect.

✅ `x-openregister-references` is **hand-authored, not derived from `$ref`** — no
producer exists in `lib/`. It is keyed by an arbitrary reference NAME, with the
target in `spec.schema`, so two properties sharing a `$ref` cannot collide.

## 🔴🔥🔥🔥 Writing COVERAGE TESTS found that pipelinq's whole SLA engine is INERT

2026-08-11, `sla-engine-and-escalation` (gate-19 43 → 0). Two product bugs, both
**measured on a live instance, not inferred**:

**1. The SLA engine never runs.** `SlaObjectCreatedListener`/`…UpdatedListener`
gate on entity types `request`/`complaint`/`klacht`/`callback`, but since
`unify-ticket-supertype` `SchemaMapService::resolveEntityType()` maps the unified
schema to **`ticket`** — and `SCHEMA_MAPPING` has **no `callback_schema` entry at
all**. Positive control: **86 seeded tickets, 0 with `slaStatus`**; a freshly
created `ticketType: request` came back `slaStatus: null`.

**2. `GET /api/sla/attainment` is a constant ZERO envelope.**
`SlaAttainmentService::loadBreachEventsInRange()` passes `register`/`schema` at
the **top level** of the OR `findAll()` config, but
`ObjectService::prepareFindAllConfig()` reads them **only from
`config['filters']`** — so the register/schema context is never set. Measured:
wrote a real `slaBreachEvent` into the configured register/schema inside the
requested bucket → the endpoint still answered `total: 0, breached: 0`.
🔑 Same family as [[or-metadata-filters-must-be-nested-under-self]] —
**an OR config key at the wrong nesting level is silently ignored, and the
endpoint answers a confident zero.**

⚠️ **OpenRegister STRIPS UNDECLARED PROPERTIES ON READ** — `customerTier`/`team`
are echoed by POST and absent on GET — so `groupBy=tier|team` can only ever key
`unspecified` until the `slaBreachEvent` schema declares them. **Even after bug 2
is fixed.**

🔑🔥 **This is the coverage programme paying for itself**: the tests deliberately
assert the *envelope, window and vocabulary* rather than numbers, **because
seeding rows would prove nothing while the endpoint is blind.** Writing an honest
test forced the discovery that the feature is inert.
✅ All **26 methods named in exclude reasons were verified present** before the
reasons were written — the waiver-rot lesson applied at authoring time.

## 🔴🔥🔥🔥 15 BROKEN CALL SITES: `register`/`schema` at top level instead of `filters.`

pipelinq**#771**. `ObjectService::prepareFindAllConfig()` resolves context from
**`filters.register` / `filters.schema`** and **never reads the top-level keys**.
Measured blast radius: **15 broken call sites across 10 files, against 79
correct ones** — SLA attainment + engine, POS tender + payment, marketing
attribution + segmentation, the deposit-timeout job, webhook processing, the
walk-in queue, ZGW.

🔑🔥 **Silent in BOTH directions**: either the mapper bails and a `catch` returns
`[]` — and an aggregation over `[]` is **`0`, not an error** — or the query
**inherits whichever register a previous caller left on the shared instance.**
⚠️ **Unit tests cannot see any of it, because they mock `ObjectService`.**

🔑🔥🔥 **THE LESSON: when two call sites disagree, the MAJORITY IS NOT THE
AUTHORITY — THE CALLEE IS.** The agent nearly dismissed the finding as a false
positive because a live, tested service used the same shape. **Its
counter-example was a second instance of the same bug.** Reading
`prepareFindAllConfig()` settled it in one look.

## ⚠️ PROCESS GAP: agents' product-bug findings were reported UPWARD but never FILED

Sub-agents surfaced real product defects to their coordinator, who relayed them
to me, and I recorded them **in memory** — but **nothing was filed in the
repos**, so they would have evaporated with the session. #771 was the first
rescued.
🔑🔥 **Memory is not the project's record.** Any product defect found while doing
gate work must be **filed as an issue in its own repo**, with the measurement,
before the session ends. Add "file it, don't just report it" to every dispatch.

## ⚠️ RETRACTED: openregister#2417 — I filed a false premise about false premises

I reported `MappingService::invalidateMappingCache()` as an unenforced invariant
on a distributed cache. **False.** `MappingMapper::invalidateCache()` **already
busts the cache** on `createFromArray`, `updateFromArray` and `delete`, removing
**id + uuid + slug**, against a prefix **byte-identical** to
`MappingService::CACHE_PREFIX`.
🔑🔥 The agent's own diagnosis: it grepped for callers of the **public method**
and never checked whether the mapper enforced it **under a different name** —
*"the exact check gate-57's documentation prescribes, which I quoted in the issue
and then did not perform."* Closed with the measurement before anyone acted.
✅ **What IS true, and much smaller**: `getMapping()` caches under whatever
identifier the caller passed and `find()` accepts id/uuid/slug, so one mapping
can hold **three keys**; the public method removes **one**. A footgun, not a bug.
Docblock corrected.

## 🔑🔥 A cross-file claim in a COMMENT that nothing checks — and no error at either end

The live invalidation had **no test at all**; two properties were held up only by
comments. `MappingMapper`'s constant is annotated *"Cache key prefix matching
MappingService"* — **a claim about another file**. Drift them and **neither side
errors**: the mapper reports success into a namespace nothing reads, and the
service keeps serving stale mappings from a **distributed** cache until TTL.
PR #2418 pins both properties (all three keys; identical prefix), each proven by
a planted true positive.
🔑 **Any comment asserting agreement with another file is an untested claim.**

## ⚠️ 13 imports from a namespace that DOES NOT EXIST
`Application.php` imported `OCA\OpenRegister\Service\Objects\` — classes live
under `Service\Object\` (**singular**). All 13 were unused, so PHP never resolved
them; **the first actual reference would have fataled at boot.** Removed.

## ⚠️ TWO measurement traps
- **`phpstan analyse <single file>` is NOT the full check.** Analysing one file
  reported `$userSession is never read` — false, because a **trait** reads it and
  was not in the file list. **Subsetting manufactures exactly that shape on
  trait-provided reads.**
- **Cancelled LOOKS like failure.** A monitor reported *"STILL FAILING: Hydra
  Gates / E2E"* for jobs that were **`cancelled`, never finished**. 🔑 **Read
  `status` alongside `conclusion`** — that is what separates them.

## 🔑🔥🔥🔥 `visible: false` BEATS `include` — a manifest cannot re-admit a hidden property

nc-vue's renderer, from `dist`:
```js
.filter(([key, prop]) => {
    if (prop.visible === false) return false   // ← runs FIRST
    if (exclude.includes(key)) return false
    if (…include whitelist…)
```
**The visibility test runs BEFORE the include whitelist**, so a manifest
`include` **cannot** re-admit a property the schema has hidden. On pipelinq's
`client` schema, `address` and `website` are `"visible": false`; `name`, `email`
and `phone` are not. Filed **pipelinq#775** (which side gives — drop from
`include`, or unhide — is a product decision).

🔑🔥🔥 **THE TEST THAT FOUND IT, after THREE refuted theories (two of them mine):
a correct mechanism must DISTINGUISH the failing case from the passing ones.**
It predicts all four runs exactly — Website failed when required, Address failed
when required, the three unflagged fields passed every time. **None of the three
earlier theories distinguished those two fields from the other three** — all five
are `readOnly` NC-Contact mirrors, all five seeded addresses are plain strings,
and the subject was already chosen *for* having an address.

🔑 **The discriminator was in the SCHEMA and the mechanism in the LIBRARY SOURCE
— no further CI round was needed.** Two rounds had already been spent on
mechanisms that fit the code but not the **shape** of the failure (one field of
four, value provably present).
✅ The replacement test pins the contract in **BOTH directions** — three render,
two absent — **stronger than the original assertion**, and it fails if either
side changes.


## Moved from MEMORY.md 2026-08-13

- ✅🔥🔥 **`<install>` is the ONLY unconditional repair hook** → [install-hook-only](reference_install-hook-is-the-only-unconditional-repair-hook.md). First install skips pre-/post-migration; upgrades skip `install`. **FIXED 08-12** in the 4 apps genuinely missing it (oc#862 swc#496 pq#812 procest#824). ⚠️ my "6 of 16" came from the STALE main checkout — **survey `git show origin/development:<path>`**. Only baseline-CREATING steps belong; verify each from its DOCBLOCK, not its name.
- ✅ **OR provisions the NC groups a config declares** → [declared-groups](reference_or-declared-group-provisioning.md) #2449/#2451/#2452 merged. The OAS `securitySchemes…scopes` slot existed but was **WRITE-ONLY**. Free-form/unprefixed; **create-only, never seeds members** → a created group is EMPTY and still denies everyone; `occ openregister:declared-groups` surfaces that.
- 🔑🔥🔥🔥 **HYDRA HAS NO DATABASE — the REPO is the record** → [hydra-no-db](reference_hydra-has-no-database-repo-is-the-record.md). An issue is about an OpenSpec change = a folder in that app's repo; **`hydra.json` beside it holds the stats/findings**. OR is the ENGINE + run ledger, **never the store**. ⚠️ `FlowNodePreflight` is ADVISORY, not enforced at save.
- 🔴🔥🔥🔥 **I MUTATION-TESTED THROUGH A BIND MOUNT AND SHIPPED THE MUTATION** → [mutation-through-bind-mount](reference_mutation-test-through-a-bind-mount-shipped.md): `sed -i` in the container rewrote the **repo**; `if (false)` was committed AND pushed. 🔑 mutate a container-local **COPY**, never the mount.
- 🔴🔥🔥🔥 **…BUT PHPUNIT IN THAT COPY LOADS THE ORIGINAL CLASS AND REPORTS GREEN** → [mutation-copy-loads-original](reference_mutation-copy-loads-the-original-class.md): NC's autoloader binds the namespace to the **installed app id**, so cwd is irrelevant. 🔑 **`ReflectionClass::getFileName()` before believing any mutation result.**
- 🔥🔥 [PHPUnit in a WORKTREE needs a COPIED `vendor/`](reference_run-phpunit-in-a-worktree-copy-vendor.md) — **copy, never symlink**. ⚠️ **`gh` is a confined snap** — cannot read/write `/tmp/claude-*`. ⚠️ host PHP too old → run via `docker exec`; `tests/bootstrap.php` needs `custom_apps`, use `bootstrap-unit*.php` for pure unit runs.
- ⚠️🔥 **Docker Desktop on WSL = separate VHDX** — prune frees **0 MB** on `/`; a full disk **truncates `node_modules`** → [WSL cleanup](reference_wsl-disk-cleanup-levers-2026-07.md). ⚠️ `down -v`, never bare `down`.
- ⚠️ NC password min 10 chars (silent fail); email @→%40 · **another workstream can leave :8080 in maintenance mode or mid-`occ`** — check `docker exec nextcloud ps aux` for `occ`/phpunit before touching it · `bootstrap-unit.php` loses **doctrine/dbal** · **no xdebug/pcov in the container** — coverage is CI-only.

## The register descriptor version is NOT `info.version` (2026-09-01)

OpenRegister decides whether to re-import an app's register by comparing
`components.registers.<slug>.version` — **not** the file's `info.version`.
`RegisterDescriptorService::inventory()` reads `$register['version']`.

dossiq#1586 renamed a schema slug and bumped `info.version` (0.13.2 → 0.14.0)
while the register descriptor stayed at 1.0.0. So
`occ openregister:descriptors:list` reported `current  installed v1.0.0 ·
shipped v1.0.0`, the import was skipped, and **the rename could never reach any
install**. The manifest queried the new slug, OpenRegister still had the old
one, and the widget rendered its EMPTY STATE — "No locations linked to this
case yet" — so the page claimed the case had no locations rather than that it
could not ask.

🔑 `occ openregister:descriptors:list` is the check: `behind` means it will
import, `current` means it will not, whatever you changed in the file.

⚠️ **A rename leaves the old schema behind.** The import unions schema ids
(hence `openregister:schemas:prune-retired`), so objects stored under the old
slug are stranded, not migrated. Count them before renaming.


## Moved from MEMORY.md 2026-09-03 (index size)

- 🔴🔥**`visible: false` HIDES A PROPERTY FROM FORM, WIDGET *AND* TABLE, and beats an explicit `include`**, and an `include` OMITTING a property renders it nowhere while `visible` is true → [visible-false-total](reference_visible-false-hides-a-property-from-every-surface.md). 🔑ask which surfaces RENDER it.
- 🔴🔥**`count()` AFTER `findAll` ON ANOTHER SCHEMA ANSWERS 0**: count honours the CONTEXT, findAll overwrites it → [count-context](reference_a-count-after-reading-another-schema-counts-the-wrong-one.md). 🔑setSchema before every count; bools must be 0/1 on pgsql.
- 🔴🔥**AN `id` FILTER IS INERT ON OR's OBJECT LIST: returns the WHOLE TABLE, 200, no warning** → [id-filter-inert](reference_the-id-filter-is-inert-on-openregisters-object-list.md). 🔑relation must sit on the CHILD; arrays filter by containment; scalar→array = 400 so `allowCreate:false`.
- 🔴**A `translatable` NAME FIELD RENDERS `{"nl":…}` IN THE HEADER**: `@self.name` keeps the raw language map → [translatable-name](reference_a-translatable-name-field-renders-raw-json-in-the-page-header.md). 🔑the sibling app without the flag renders clean.
- 🔴🔥**ADDING `format` TO A PROPERTY IS A *BREAKING* SCHEMA CHANGE** (409 `constraint_tightened`), so a UI hint like `format: textarea` makes every register import need an acknowledgement → [format-breaking](reference_adding-format-to-a-property-is-a-breaking-schema-change.md). 🔑presentation goes in the manifest's `fieldOverrides`.

## An unresolvable filter key returns ZERO rows, it is not ignored
`MagicSearchHandler::applyObjectFilters()` emits literal `1 = 0` when a filter key does not resolve to a column. So filtering on a property the schema does not declare does not "fall through" — the query matches **nothing**, forever, silently. Paired with the other half (a save of an undeclared key stores nothing, because no column exists), a name mismatch between PHP and the shipped schema is invisible in both directions.

Measured 2026-09-03 on dossiq's StUF outbound stack (dossiq#1779): **8 drifted fields** across `zaaksysteemMapping`, `stufMessage` and `stufEndpoint` — a Dutch→English rename (#842) that deliberately "excluded the whole StUF directory to protect the wire", which was right for StUF element names and wrong for register payload keys, while the schema JSON and the Vue were renamed anyway. Consequences: `StufCaseMappingStore::find()` could never match, so `persist()` duplicated per outbound message and `actualiseerZaak()` answered `NO_MAPPING` for cases it had just created; every async Bv01 confirmation was dropped; the zender endpoint lookup never resolved; the admin audit log's kind filter never applied (Vue sent `messageKind`, the controller read `berichtSoort`).

🔑 It stayed latent only because the fragment declared `registers`/`schemas` at the TOP level, so the importer never created those schemas — a later fix to the fragment shape is what would have made it live. **A dormant schema hides its own drift**; check declared-vs-used names when you make a fragment importable.

🔑 The honest test: build the fake FROM the shipped schema so it drops undeclared keys and returns nothing for unresolvable filters, exactly as live does. A fake that reads back whatever the caller wrote cannot fail. See [[a-fake-that-agrees-with-the-caller-cannot-fail]] and [[the-filters-query-param-is-inert-in-useobjectstore]].

## `register`/`schema` must be nested under `filters`, or they are INERT — and the read then inherits leftover context
`ObjectService::prepareFindAllConfig()` reads `$config['filters']['register']` and `$config['filters']['schema']` **and no other key**. Pass the pair at the TOP level of the config and neither `setRegister()` nor `setSchema()` is ever called: the filters are silently ignored and `findAll()` runs against whatever `$currentRegister`/`$currentSchema` happen to be set from earlier work.

That leftover state is **deterministic, not random**, which is what makes it dangerous: `saveObject()` sets the context and **never restores it**, while `find()` puts it back in a `finally`. Measured 2026-09-04 (openregister#3408): `MigrateRegisterFlowsToTable` asked for register `flows` / schema `flow` at the top level, inherited the context left by `ImportCredentialBrokerRegister` four repair steps earlier, and copied that descriptor's **two** example `brokeredcredential` objects into the flow table as ownerless, node-less, edge-less "flows". Those artefacts then nearly propagated a wrong precedent into another app, because `__system__` — merely what OR stamps on a sessionless write — looked like a convention.

🔑 **17 of 20 callers in `lib/` nest it correctly**; the outliers were this migration plus `VocabularyController` and `VocabularyImportService`. Sweep for `findAll(`/`count(` with `register`/`schema` outside `filters`.
🔑 A repair step or `occ` path must also pass `_rbac:false,_multitenancy:false` — it has no session, so a scoped read returns nothing. See [[occ-runs-as-anonymous-so-every-objectservice-call-needs-flags]].
🔑 The test that would have caught it asserts the **arguments** handed to `findAll()`. Every fixture there mocked it to answer regardless of what was asked, and **a mock that answers any question cannot report a wrong one** — the same family as [[a-fake-that-agrees-with-the-caller-cannot-fail]].

## An aggregate reference resolves by SLUG, and a miss injects null silently
`AggregateReferenceResolver::resolveOne()` → `AggregationRunner::runAdhocByRef()` → `RegisterScopedSchemaResolver::resolvePair()` → `SchemaMapper::findInIds()`, whose WHERE is `uuid = ?` OR `LOWER(slug) = LOWER(?)`, plus `id = ?` only when the ref is numeric. **Nothing matches the register document KEY, and nothing matches `title`.** A miss throws `SchemaNotInRegisterException`, which `resolveOne()` **catches**: it logs `Aggregate-reference resolution failed` and injects **null**, and the save succeeds.

Measured 2026-09-04 (decidiq#1143): 9 targets, **6 broken** — `Decision`'s three stage counts (named `DecisionStage`, slug `decision-stage`) so `routeComplete` was false on every decision, and `Meeting`/`Goal`'s action-item counts (named `ActionItem`, slug `action-item`) so `actionItemCompletionRate` — plotted live by `GovernanceHealthWidget` — was a flat zero the whole time. The other **3 resolved only by coincidence**: their slug happened to be the key lowercased.

🔑 `CalculationAnnotationValidator` checks the block's SHAPE and that `@aggregate.<name>` names a declared reference. **It never loads the target.** That is how this survived a previous pass that corrected the annotation *key* on the very same declarations. A sweep must resolve each target against the shipped slugs — count what you checked, then assert — not merely validate well-formedness.
🔑 Sibling annotation, deliberately left: `x-openregister-aggregations` (the REPORTING annotation) also carries key-shaped `schema` values, but `AggregationRunner` never reads a `schema` key there — a cross-schema target is spelled `from` — so those are inert rather than wrong. Changing them would change what the reporting endpoint returns.

## `statusType.name` is x-translatable, so a flow must not name a status by its literal name
Measured 2026-09-04 (dossiq#1818): the shipped case flow named six statuses by literal name. Three separate problems, in rising order of subtlety: only 1 of 20 case types carried all six (8 of 18 demo runs failed); `Onderzoek` / `Beoordeling` / `In behandeling` are all correct names for the same phase in different case types; and **`statusType.name` is declared `x-translatable`, so a language change alone breaks the reference**. Scoping the trigger instead is not available — `TriggerObjectNode::configKeys()` admits only `event`, `register`, `schema`, and the trigger index is keyed on that triple, so a shipped flow runs for EVERY case type and can never name a per-installation case-type uuid.

🔑 The fix is a **role** on the status (`intake`, `pending-info`, `in-progress`, `review`, `closed`, `stranded`), with the literal name kept as fallback so unannotated case types behave exactly as before. A step declared `required: false` whose role does not resolve **records itself as skipped**; a required one fails, named.

## `STATUS_STOPPED` with a NULL error is indistinguishable from a clean end
`FlowEngine::outcomeForFailedStep()` returned `STATUS_STOPPED` and wrote no `error`, so a run whose step FAILED was byte-identical in the runs table to a legitimate guard-branch stop — the failure appeared only in the last entry of the JSON `log`. `STATUS_FAILED` already existed, was already set by the worker and advancer, and was already ranked most-severe in `FlowRunCommit::SEVERITY`; the engine simply was not using it (fixed in both walks, openregister#3425).

🔑 Second bug that fell out: **`SubFlowNode::itemsFrom()` treats `stopped` as success**, so a sub-flow whose step failed handed stale items to its parent as though it had finished.
🔑 The test that catches this asserts the **difference** between the two outcomes in ONE test. Two separate tests each pass on the broken code — which is exactly how it shipped.

## A partial save is refused as an incomplete object — and it keeps recurring
OpenRegister validates a save payload as the **complete object** and stores exactly that. So sending only the changed properties makes every required property "missing", and the write fails. Seen three times in three days, in three apps, each time silently:
- **decidiq#1107**: `completeAndAdvance()` saved `['status','outcome','decidedAt']` + uuid; the stage schema requires `sequence`/`stageType`/`decisionMakerType`/`label`, so every route sign-off 400'd — after the approval-action row had already been appended, leaving orphans.
- **dossiq#1819**: `WorkflowDefinitionRepository::save()` sent only the change, so `workflowTemplate`'s required `title`/`caseType` went missing (`publish returned null`, caught and swallowed). The **same shape** silently broke `caseType.workflowDefinition` pinning: **9 pins failed, 0 case types pinned**.
- A **second, hidden layer** in the same fix: a read hands `steps`/`transitions`/`nodePositions` back **decoded**, so a read-modify-write must re-encode them or the save fails with `Property 'steps' should be type 'string' but is 'array'` — the same round-trip trap as dossiq#1754's `routeSnapshot`.

🔑 Use the sanctioned merge path (`patchObject()`, RFC 7386-shaped, which reads-merges-validates through the same audit path) rather than hand-rolling read-modify-write. 🔑 A fake that accepts partials cannot fail: make the test double **validate required properties** exactly as live does.

## A status name that resolves may belong to another case type
dossiq#1819: a VTH catalogue entry named status `Inspectie`, which exists — on `toezichtzaak-milieu`. Its own case type `toezichtzaak-bouw` carries `Inspectie fase 1..3`. So the reference reads as correct, resolves against the instance, and never binds for the template that needs it. 🔑 Resolve a child by (parent, name), never by name alone, and have the resolver **name every reference it could not bind** instead of counting them into a lump ("5 skipped (already present or unresolved)" hid 1 of 6 catalogue entries being dropped).

## 🔴 `DELETE /api/deleted/{uuid}` permanently destroys LIVE archival records
`DeletedController::destroy` guards with `getDeleted() === null`, meaning "only purge what is already trashed". But `ObjectEntity` declares `protected ?array $deleted = [];`, so a **live** object answers `[]`, not `null`, and the guard never fires. Verified 4/4 on a rig 2026-09-04: create a case whose schema declares `x-openregister-archival`, call the purge endpoint, it is gone. `DELETE /api/objects/.../{id}` correctly refuses the same row with `403 SCHEMA_ARCHIVAL_IMMUTABLE` — this is a **second door with no such check**, on a product whose customers are legally required to retain those records.

🔑 The defect shape generalises: **a property declared `?array $x = []` compared with `=== null` is a guard that never fires.** Sweep for it.
🔑 It was found only because dossiq's e2e teardown *depended* on it to purge archival fixtures (dossiq#1824, deliberately, with a comment and a verify step that reds once OpenRegister closes the hole). A test that works by exploiting a data-destruction bug is a finding, not a fixture.

## A `$ref` JSON Pointer in a schema silently produces an UNTYPED property
OpenRegister reads `$ref` as a **bare relation slug**, so `{"$ref": "#/components/schemas/gdprClassification"}` resolves to nothing: the property carries **no `type` at all**, its column falls back to `text`, and every object declaring it is refused at import. Measured 2026-09-04 (dossiq#1822): 9 shipped demo objects across three schemas, 0 rows landing on a fresh install.

🔑 An untyped property never reaches the **enum** check either, so it can hide a second refusal behind the first — here the enum had been anglicised to `financial` while the data and spec both said `financieel`. Fixing only the type would have left those rows refused for a newly visible reason.
🔑 gate-108 catches undeclared KEYS, not mistyped VALUES; gate-101 catches the generated mock copy. Between them no new gate was needed — but the *cause* (an untyped property accepts anything) is invisible to both, so an app-local shipped-data type test earns its place.

## `MagicMapper::findAll(ids: …)` needs a Register AND a Schema, or it returns [] with only a log line
It cannot know which magic table to read without both entities, so it logs `[MagicMapper] findAll() called without register/schema context` and answers `[]`. Any caller that treats that as "nothing matched" silently does nothing.

Measured 2026-09-05 (openregister `4be2adc`): `PermissionHandler::filterUuidsForPermissions()` — the ONLY permission gate on `POST /api/bulk/.../delete`, and the list `ObjectService::deleteObjects()` iterates — resolved its candidates that way and has neither entity. So the filter answered `[]` for every input, the loop ran **zero** iterations, and the endpoint reported `requested 1, deleted 0, skipped 0` while deleting nothing. Fixed with `findMultipleAcrossAllMagicTables()`, the cross-table lookup the same method already runs over the same UUIDs 40 lines later.

🔑 When an endpoint's own accounting does not add up (`requested ≠ deleted + skipped`), the row was lost in a lookup, not in the response.
🔑 A bulk operation spans magic tables, so a gate must read **the row's own** schema, not the route's — a route-scope fallback would judge a cross-table row against somebody else's annotation.
🔑 Archival immutability now has FOUR doors: `objects#destroy`, `deleted#destroy` (#3428), `bulk#delete` (`4be2adc`), and `bulk#deleteSchema` via `SchemaDeletionService`, which mentions the annotation nowhere. `Schema::hasArchivalAnnotation()` is the canonical predicate; anything that removes objects must ask it.

## A recovery path that DROPS a table on a substring match (the fifth door)
`MagicMapper::bulkUpsert()` recovered from a failed write by calling `ensureTableForRegisterSchema(force: true)`, which **drops and recreates** the table. Its selector was `str_contains($message, 'does not exist')` — and PostgreSQL prints that same substring for a missing **column** (42703), type, operator and constraint, not only a missing table. Any of those on a populated table would have emptied it **with no audit entry and no error**. Found 2026-09-05 (openregister#3432) while sweeping for deletion doors; fixed to check the live connection (not the memoised `tableExistsForRegisterSchema`) and re-throw when the table is there.

🔑 A "self-healing" branch is a deletion path. Audit every recovery that recreates, resets or reinitialises storage as carefully as an explicit delete, and never select one on a substring of an error message.

## Archival immutability: the rule Ruben set, and why an audit trail is not a defence
Decided 2026-09-05: **refuse over HTTP always; over CLI only behind a NEW `--force-archival` flag.** Reusing the existing `--force` would have been wrong — it means "this schema still owns objects", which an operator passes without having said anything about retained records. Shell access is the authorization boundary an HTTP caller cannot cross, the same bargain `occ openregister:objects:purge --force` already strikes.

🔑 The argument that had to be rejected: `SchemaDeletionService` audits every object into the hash-chained trail before dropping the magic table, which reads like a design for deliberate destruction. But **an audit entry records that a record was destroyed; it is not the record.** A retention obligation is discharged by still holding the row. Destroying carefully is not a licence to destroy.
🔑 Ruben also ruled (2026-09-05): a **GDPR/AVG erasure request loses to a retention obligation** — refuse those rows, record it, and report the ground back to the requester (art. 17(3)(b)), while non-archival rows in the same request proceed. And `ReferentialIntegrityService` must **not tombstone an archival child**: skip it, name it in the result, let the parent delete proceed.

## A value-rename migration keyed by property but applied BY COLUMN corrupts every table that shares the name
dossiq#1839: `RenameDutchValueDecisions::VALUE_MAP` was keyed by property and applied **by column name, against no schema, to every shard table, on every `maintenance:repair`**. 17 entries reached four properties whose vocabulary belongs to a **standard** — `confidentiality` (case, caseType, document, documentType), `vertrouwelijkheidaanduiding` (informatieobject, informatieobjecttype), `stufMessage.status`, `zaaksysteemMapping.synchronisationStatus`. The map's own docblock had always excluded exactly those.

🔴 The sharp edge: `openbaar` → `public` made `InformatieobjectAccessGuard` — which **fails closed on a level it cannot rank** — treat the *most public* documents as the *most secret*. Invisible to an admin (top clearance), total for everyone else, and it therefore presented as an **RBAC bug**: "non-admins cannot write cases at all". They always could.

🔑 Deciding which side to move was evidence, not taste: **no schema declared any of the 17 replacements**, and the shipped seed data was valid as written (417 payloads, 0 violations) — it only became invalid *when the repair ran*. The slip's tell was that **5 of 8** statutory levels mapped, leaving `public` and `internal` beside an untouched `zaakvertrouwelijk`.
🔑 A rename touching a property whose values come from a standard (ZGW, StUF, an archival scheme) is not a rename — check for an identity `valueMapping`, a guard that ranks the values, and any UI filtering on them before changing one.

## `isInGroup()` cannot tell a missing group from an empty one
dossiq gates access on **9 Nextcloud groups and provisions 2**, so process mining, AI audit export, KCC citizen lookup and free-form transitions were **permanent silent denials** for every non-admin — indistinguishable from "you are not a member". See also `RbacGroupCollector::RESERVED_PRINCIPALS` omitting the virtual `authenticated` principal (openregister#3428), which made a working grant report as granting nobody anything.
🔑 Every group a gate names must be provisioned at install, and a denial should be able to say *which* of the two it is.

## 🔴 Every flow run announced "completed" at every mid-flow firing (openregister#3454)
`FlowEngine::fireOnStream()` computed `enabledAfter` as `$streams->workRemains($workflow->getEnabledTransitions($subject))`. `workRemains()` answers from the walk's **in-memory** stream picture, and `FlowStreamWalk::commitFiring()` only refreshes that picture **after** the commit — so it compared the NEW enabled transitions against the OLD places. On a linear flow those never intersect, so it answered "no work remains" at **every ordinary firing**. `FlowRunCommit::applyDerivedStatus()` then fell through to `setStatus($severest ?? COMPLETED)`, `FlowRunMapper::update()` saw a terminal row and announced it.

So **every terminal listener fired on every firing of every run**, for as long as this existed. Run-scoped locking was simply the first feature to notice, because its release listener stripped a live parked run of its locks (`Released 1 object lock(s) of run … (completed)` for a run stored `suspended`). The park path had the mirror bug: `workRemains()` was an *argument* to `park()`, evaluated before the stream was marked parked, so the stream's own token still counted.

🔑 Fix shape: `workRemains(transitions, produced, settling)` — **the caller states what its commit is about to change**, rather than the callee guessing from a stale picture. Over-counting degrades to `queued` and self-corrects; under-counting is what manufactured a false terminal.
🔑 Diagnostic lesson: the PR's claim ("the predicate is `isTerminal()` on the persisted row, not a whitelist") was **true and beside the point** — the row genuinely said `completed`, transiently, mid-pass. When a guard looks right, check what it is being *told*, not just what it asks.
🔑 The same predicate had the inverse hole: a **user's** lock did not refuse a run running as its holder, so the run took the extend branch, rewrote the person's lock as its own, and destroyed it on ending.
🔑 `core/img/actions/lock.svg` and `unlock.svg` exist in **no** Nextcloud version (32, 33, 34 all checked), and `palette()` silently dropped any node whose icon failed to resolve — so both shipped nodes were invisible in the editor with no error anywhere.

## `saveObject()` REPLACES, it does not merge: a partial save WIPES the object

`ObjectService::saveObject(object: [...], uuid: $id)` writes what it is handed
as the WHOLE object. There is no merge or patch mode, and no flag for one.

    // dossiq, stamping a file id onto a just-stored document
    $objectService->saveObject(
        object: ['fileId' => $fileId],       // <- everything else is GONE
        register: $r, schema: $s, uuid: $infoId
    );

The schema required four properties, so the write was refused:

    The required properties (title, fileName, vertrouwelijkheidaanduiding,
    informatieobjecttype) are missing.

🔑 **The failure surfaced nowhere a user could see.** The upload handler caught
the throwable and returned `success: false` PER FILE, while the controller still
answered **201 Created**. The Documents tab stayed empty and the dossier read
`{"total":0,"groups":[],"informatieobjecten":[]}`. Nobody could add a document
to a case, and every check was green. It also took document GENERATION down,
because that path files its rendered template through the same method.

✅ **Re-save the whole object with the field added**, never the field alone.

⚠️ **Two general lessons beyond OpenRegister:**

1. **A per-item result list inside a 2xx hides a total failure.** If nothing was
   created, do not answer 201 — the browser reads the STATUS and shows nothing.
   Partial success can stay 201; zero success cannot.
2. **A test can pin the defect.** `ZaakdossierServiceTest` asserted
   `assertSame(['fileId' => 4711], $written)` — the buggy one-key write, spelled
   out and locked in. Ask what a test would say if the behaviour were CORRECT.

## `saveObject()` REPLACES, it does not merge: a partial save WIPES the object

`ObjectService::saveObject(object: [...], uuid: $id)` writes what it is handed
as the WHOLE object. There is no merge or patch mode, and no flag for one.

    // dossiq, stamping a file id onto a just-stored document
    $objectService->saveObject(
        object: ['fileId' => $fileId],       // <- everything else is GONE
        register: $r, schema: $s, uuid: $infoId
    );

The schema required four properties, so the write was refused:

    The required properties (title, fileName, vertrouwelijkheidaanduiding,
    informatieobjecttype) are missing.

🔑 **The failure surfaced nowhere a user could see.** The upload handler caught
the throwable and returned `success: false` PER FILE, while the controller still
answered **201 Created**. The Documents tab stayed empty and the dossier read
`{"total":0,"groups":[],"informatieobjecten":[]}`. Nobody could add a document
to a case, and every check was green. It also took document GENERATION down,
because that path files its rendered template through the same method.

✅ **Re-save the whole object with the field added**, never the field alone.

⚠️ **Two general lessons beyond OpenRegister:**

1. **A per-item result list inside a 2xx hides a total failure.** If nothing was
   created, do not answer 201 — the browser reads the STATUS and shows nothing.
   Partial success can stay 201; zero success cannot.
2. **A test can pin the defect.** `ZaakdossierServiceTest` asserted
   `assertSame(['fileId' => 4711], $written)` — the buggy one-key write, spelled
   out and locked in. Ask what a test would say if the behaviour were CORRECT.

## Moved out of MEMORY.md, 2026-09-08

- 🔴🔥**OR SKIPS THE REGISTER IMPORT ON A STORED FINGERPRINT** (`imported_config_<app>_version`/`_hash` under **openregister**): the 2nd `occ upgrade` imports NOTHING → [import-fingerprint](reference_openregister-skips-an-import-on-a-stored-fingerprint.md). 🔑the FIX is `POST /apps/<app>/api/settings/load` (forced import), not fingerprint surgery.

## `x-openregister-prefill` fills a FORM, not a write (2026-09-08)

🔴 **A `prefill` block is a UI affordance, and server code that treats it as a
write path silently writes nothing.** `case.properties.caseType` declares
`{"fields": {"title": "title", "status": "initialStatus", "assignee":
"defaultAssignee"}}`, and `CaseCopyService` left `status` out of its payload on
the stated grounds that the prefill "is the one write path for a new case's
status".

Measured against a running register:

    POST /api/objects/dossiq/case  {title, caseType, startDate}
    (the caseType's initialStatus IS set)
    -> stored status: null

So **every copied case had no status at all** — off every status-filtered lens,
no available transitions, Unknown in the header. dossiq#2024.

🔑 The unit test asserted `status` was ABSENT from the write, i.e. it described
the implementation's choice rather than the outcome, and passed for as long as
the feature was broken. Same class as
[[a-guard-test-must-be-mutation-checked]]: assert what the user gets, not what
the code does.

## Moved from MEMORY.md 2026-09-09 (router over budget)

- 🔴🔥**OR's `saveObject()` REPLACES, NEVER MERGES**: a one-key write WIPED the document, upload answered **201 with `success:false`** per file, and nobody could add a document to a case → [or-gotchas](or-gotchas.md). 🔑a per-item list inside a 2xx hides a TOTAL failure.

## 🔴🔥 `oc_openregister_objects` IS EMPTY: OBJECTS LIVE IN MAGIC TABLES (measured 2026-09-11)

**Any query against `openregister_objects` returns nothing on a migrated install.**
Measured on the shared dev database: `oc_openregister_objects` = **0 rows**,
`oc_openregister_table_%` = **1320 tables**. `BlobMigrationJob` drains the blob
table into per-schema magic tables every 5 minutes and DELETES the originals, so
the legacy table empties out and stays empty.

Each magic table carries the metadata as underscore columns, `_retention` and
`_tmlo` among them (full set: `_id _uuid _slug _uri _version _register _schema
_owner _organisation _application _folder _name _description _summary _image
_size _schema_version _created _updated _expires _files _relations _locked
_authorization _validation _deleted _geo _retention _groups _tmlo _quality`).
Table name is `oc_openregister_table_<registerId>_<schemaId>`; resolve it with
`MagicMapper::getTableNameForRegisterSchema()` or `SchemaTableMigrator::tableNameFor()`.

**What it cost:** `RetentionService::findEligibleForDestruction()` and
`DestructionCheckJob`'s pre-destruction notification scan both selected from
`openregister_objects where retention is not null`, so **no destruction list and
no pre-destruction warning was ever produced** on a migrated install, silently.
`TransferCheckJob::findEligibleObjects()` was separately a stub returning `[]`.
A sweep that finds nothing looks exactly like a sweep with nothing to find.

🔑 **Do not filter on JSON inside SQL here.** OR runs on PostgreSQL AND
MySQL/MariaDB and their JSON path syntax differs; the existing code pages rows
and filters in PHP for that reason. Keep that property.

🔑 `HyperFacetHandler`, `SettingsController` and `BlobMigrationJob` still name
the legacy table too. Before trusting ANY count or sweep that reads it, check
whether the install has migrated.

---

## A schema configuration key OpenRegister does not know is dropped in silence

Learned 2026-09-13 shipping `people-on-objects` (openregister#3690) and
`people-on-the-case` (dossiq#2683).

`Schema::setConfiguration()` validates per key and **drops any key its own
vocabulary does not list**, deliberately, so a typo surfaces as an absent
feature rather than a persisted no-op. The write returns success; a read-back
is the only way to tell. Two consequences, both measured:

- The documented `x-contactRoles` role enum in
  `docs/Integrations/contacts.md` was never read by any code, and setting it
  never did anything for as long as the page has existed. Its replacement
  (`configuration.linkRoles`) had to be added to the validator to exist at
  all.
- An app that writes a configuration key from a repair step against an
  OpenRegister that predates the key gets a silent no-op. dossiq's
  `SyncCaseRoleVocabulary` reported "39 roles" while the schema kept none,
  until it was changed to read back what the schema kept and warn.

🔑 **Write, then read back.** When one app writes another's schema
configuration, assert the key survived; the write's success proves nothing
about the key.

🔴🔥 **An import that drops a schema answers 200; the reason is only in the `nextcloud-log-e2e` artifact.** Reproduce offline with openregister's own validators → [[a-green-local-suite-that-ci-reddens-five-ways]].
- 🔴🔥**A FLOW SEEDED AS A REGISTER OBJECT RETURNS 201 AND CAN NEVER RUN** (the table is the only store; the register's own descriptor lies) → [shipping-a-flow](reference_shipping-an-openregister-flow-from-a-leaf-app.md). 🔑ship as `x-openregister-flows` on a SCHEMA; read `oc_openregister_flow_runs` FIRST.

## Flow templates: an object-write does not put its fields back on the item

🔴 **`openregister.object-write` updates the OBJECT, not the ITEM.** A later `{{someSchemaProperty}}` therefore renders **EMPTY**, not stale. Measured 2026-09-23: `{{branch}}` and `{{issueNumber}}` were blank in every step after the write that stored them, while the record itself held the right values. 🔑 Read the PRODUCING STEP's own output instead: `{{branchResult.branch}}`, `{{issueResult.number}}`. An agent handed the empty one invents a value → [[an-agent-handed-an-empty-value-invents-one]].

🔴 **Two placeholder evaluators, disagreeing about dotted paths.** `FlowValueTemplate::valueAt()` walks `a.b.c`; `NotificationTemplating::interpolate()` did a flat `array_key_exists`. So an `object-write` storing `{{issueResult.number}}` worked while `send-talk-message` and `send-notification` printed the placeholder verbatim into a Talk room, four messages running. Fixed in openregister (dotted lookup added LAST, so a flat key containing a dot still wins). 🔑 If a template resolves in one node and not another, suspect two evaluators before suspecting the data.

🔴 **A `user-task` writes an OBJECT under its `outcomeKey`** (`taskUuid`, `outcome`, `completedBy`, `completedAt`, …), not a string. Writing it straight into a string schema property fails validation several steps LATER, reading as a schema problem rather than a template pointing one level too high. 🔑 `{{specAcceptedBy.completedBy}}`, not `{{specAcceptedBy}}`. A user-task cannot capture free text at all: use `openregister.await-signal`, whose whole posted payload lands under its `signalKey`.

🔴 **`FlowSuspension` DISCARDS the item mutations made on the way to the throw.** State a suspending node needs across wakes goes in `FlowNodeResumeState`, not on the item. A deadline written onto the item was recomputed from `now` on every heartbeat, so the timeout could never expire.

## Two sibling endpoints with opposite filter grammars

🔴 **OR's `objects` and `aggregations` endpoints spell filters OPPOSITELY**, and each answers the other's shape with a confident wrong number, never an error. `objects` wants BARE keys and reads `filter[x]` as the empty set; `aggregations` wants `filter[x]` and DROPS a bare key, returning the whole register. openregister#3611 → [[two-sibling-endpoints-with-opposite-filter-grammars]]. *(Moved here from MEMORY.md 2026-09-23 for budget; the reference file is unchanged.)*

- 🔴 **A `$ref: <SchemaTitle>` RESOLVES ONLY WHEN THE TITLE IS ONE WORD** (learniq 2026-09-25): the objects API answers `Cohort` and `cohort` alike but 404s `ReportPeriod` and `LearnerProfile` (slug is `report-period`); the related widget calls the API with the `$ref` verbatim, so every Related panel on a multi-word ref is silently blank. learniq: 128 properties, 52 schemas. 🔑 test one multi-word ref with curl; fix the resolver (slugify), not 128 refs. Evidence: learniq round `compare/learniq-defect-triage.md` entry 7.

- 🔴 **A CLEAN AUTO-MERGE CAN STILL COLLIDE ON THE REGISTER VERSION**, and a schema change with NO bump never re-imports on an existing install (portaliq #691, #685, 2026-09-27) → [[a-clean-auto-merge-can-still-collide-on-a-register-version]]. 🔑compare the version VALUE to development's tip after every merge.
- 🔴🔥**`ObjectService::findAll(['register'=>…,'schema'=>…])` READS NOTHING: `prepareFindAllConfig()` takes register and schema ONLY from `filters`** (found 2026-09-27 by the learniq assessment lane: ~170 call sites in learniq `lib/` ran with no schema or the previous call's, e.g. `SubmissionWindowGuard::loadAssignment()`; `PeerReviewAllocationService` read nothing at all). Sweep = learniq change `findall-config-filters-sweep`. 🔑a findAll that returns empty is not proof of empty data; check the config shape first. Same lane: `available-actions` ignores per-transition `authorization`, so a button shows and the server refuses it.

- 2026-09-27 CORRECTION to "unknown configuration key is dropped in silence": an unknown key inside an authorization `match` is KEPT and evaluated as literal data (planninq `$lookup` became `project IN ("Array")`, fails closed); only a top-level action name is refused at save. See planninq#681, openregister#4089.

- 2026-09-27: a `create` authorization rule with a `match` refuses EVERY non-admin: `ObjectService::checkSavePermissions()` evaluates create without the object, so the match runs against {} (openregister issue filed 27 Sep). Scope creation by a listener on ObjectCreatingEvent instead.
- 🔴**A DUPLICATE JSON KEY IN A REGISTER DESCRIPTOR IS INVISIBLE TO EVERY CHECK AND KILLS ONE SCHEMA SILENTLY** (filinq #1203, 2026-09-28: `slug` written at schema level as a property definition; `json_decode` keeps the LAST key, the schema's slug became an object, `ImportHandler::importSchema` refused it and the import reported success; fresh installs get no `template` schema). 🔑a duplicate-key scan (a JSON parser with an object_pairs_hook) belongs next to check:register; fix = filinq #1219 `SchemaSlugIntegrityTest`. Same family as the slugless fragment.

- **A full save by a writer who cannot read a field erases it (or#4170, found 29 Sep 2026 in humaniq#552).** Property-level authorization strips the field on read; the client sends the record back without it; OpenRegister treats the omission as a blank. Any app that adds field-level rules needs a pre-save listener that keeps the stored value for fields the writer cannot read (humaniq `FieldAccessListener` is the pattern), and readers that aggregate (reports, occ commands) must read past the field filter. Also: on CREATE the rule is checked against an empty record, so a restricted field cannot be written in the creating save.

- **A register-level `authorization` block becomes the baseline of every schema that has no rules of its own, and an action missing from a non-empty block is refused** (larpinq, 30 Sep 2026). Adding only `manage: [gamemasters]` to a register would have refused read and write on eight rule-less schemas to everyone but admins. 🔑 before adding ANY key to a register's authorization, list the schemas without their own block and give them explicit rules first.

- **The filtered object-event subscription never filtered `ObjectUpdatingEvent` (or#4275, 3 Oct 2026).** `ObjectEventProxyListener::identify()` read only `getObject()`; the pre-update event has only `getNewObject()`, so it was "undecidable" and EVERY pre-update subscriber (34 on :8080) ran on EVERY update in every register. Seen as: humaniq's `ManagerDeputyListener` refused a portal dossier update ("Name both the manager and the deputy.") and opencatalogi logged only "portal action failed"; the reason sat in the log entry's `data.reason`. 🔑 when a write fails with a message foreign to the app, `grep -rln "<message>" */lib` across the fleet finds the listener; then ask the proxy (`wants()` via reflection) whether it should have run. Same family as [fake-event](reference_a-listener-test-that-fakes-the-event-hides-a-wrong-accessor.md): accessor names differ per event class.

- 2026-11-23 harvest (session e7f5038b, 25 Oct 2026): follow-up to "a full save by a writer who cannot read a field erases it". openregister #4862 now keeps any protected field a save leaves out (leaving out `restricted` had reopened a restricted document to all staff), and #4869 adds the field-level check to every bulk-save path, including the multi-schema save, which had checked no field rights at all. System writes (cron, integriq syncs, the example-set installer) to protected fields are refused unless explicitly exempted. When adding a field-level rule, test single save, PUT with the field omitted, bulk save and system writes.

- UPDATE to the bullet "a `create` authorization rule with a `match` refuses EVERY non-admin": fixed by openregister#4152 (closes #4094, 28 Sep 2026). A create match now sees the incoming data, and create is exempt from the private scope gate. Before that fix, planninq#683 enforced membership on create with ProjectMemberAccessListener on ObjectCreatingEvent. Check the openregister version before relying on either behaviour.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (173)

- [[or-rbac-and-multitenancy-intent-2026-01]]: Ruben's January 2026 design rules for OpenRegister RBAC: read-public schemas skip multitenancy unless _multi=true, logged-in users keep public rights, unowned objects belong to the default organisation, rules are CRUD with conditions
- [[write-to-magic-tables-never-fall-back-to-blob]]: Ruben ruled on 2026-01-26 that OpenRegister writes always go to the register/schema magic table, never fall back to the blob table, and an object never lives in both
- [[organisations-profiles]]: OpenRegister Organisations and User Profiles
- [[a-clean-auto-merge-can-still-collide-on-a-register-version]]: portaliq 2026-09-27: merging development into two lane PRs showed NO conflict marker on lib/Settings/portaliq_register.json, yet both the branch and development had bumped the register to 0.27.0 for different schemas; and one PR (#685) had added a property with no version bump at all, which OpenRegister would never re-import on an existing install. Check the version VALUE against development's tip after every merge, and count bumps in a PR review.
- [[a-config-import-retried-after-a-500-duplicates-its-objects]]: OpenRegister's per-configuration import can answer 500 and still write rows; a fallback import that runs anyway writes them again, and the duplicate slug then 500s the detail route
- [[a-count-after-reading-another-schema-counts-the-wrong-one]]: OpenRegister ObjectService::count() honours the register/schema CONTEXT, not the ids in its own filters, and findAll() overwrites that context — so a count issued after reading another schema silently answers 0.
- [[a-lock-key-over-64-characters-surfaces-as-a-403]]: Nextcloud's oc_file_locks.key is varchar(64); a longer lock path makes postgres refuse the insert and a generic controller catch turns it into a 403 that looks like RBAC
- [[a-profile-descriptor-must-not-declare-its-register]]: An OpenRegister descriptor that declares an existing register re-points its application and hydrates over its authorization baseline; per-object @self avoids that.
- [[a-read-only-authorization-block-broke-writes-again]]: Adding a read-only authorization block to a schema silently closed create/update for that schema's own service — caught only by Newman, not by any unit test or gate
- [[a-rejected-schema-import-poisons-the-shipped-baseline]]: OpenRegister recorded a schema's shipped baseline BEFORE the write; when that write was rejected the next import read live-vs-baseline as an admin's local edit and kept the OLD properties while writing the NEW version (fixed openregister#4280; a poisoned instance needs the baseline row deleted)
- [[a-resave-path-must-turn-json-string-properties-back-into-strings]]: dossiq stores 19 JSON properties (e.g. case.statusHistory) as strings; OpenRegister reads them as arrays and only the PATCH path re-encodes them, so rematerialise and other re-save paths failed validation.
- [[a-schema-fragment-without-a-slug-is-rejected-and-the-reimport-says-success]]: pipelinq shipped 16 schemas in register.d fragments without a `slug`; openregister rejected each one, imported the other 115, and the app's re-import endpoint answered \"Configuration re-imported successfully\". Nine days dark (2026-09-18 to 09-27).
- [[a-schema-slug-rename-in-a-repair-step-runs-after-a-boot-time-register-import]]: On Nextcloud 35 an app's register import in boot() runs before every repair step (AppManager loads the app first), so a schema slug rename done as a repair step finds the new schema already imported and strands the data; do the rename in a database migration
- [[a-self-loop-transition-runs-no-guard-and-no-action]]: An OpenRegister transition whose from-state equals its to-state runs no requires guard, no lifecycle action and no transition-level authorization, because both lifecycle listeners return early when the value is unchanged
- [[a-system-provisioned-or-object-needs-unowned-or-its-first-user-owns-it]]: Saving with `_rbac: false` still makes the logged-in user the object's owner (SaveObject::applyOwnerAttribution), so a shared agent provisioned on a user's first request belonged to that user until `_unowned: true` was added.
- [[a-translatable-name-field-renders-raw-json-in-the-page-header]]: A schema property marked `translatable: true` that is also the objectNameField makes OpenRegister store the unresolved language map in @self.name, so the detail page headline renders `{\"nl\":\"...\"}` verbatim.
- [[a-wrong-typed-fragment-key-500s-the-import-and-every-fragment-schema-vanishes]]: A register.d fragment value of the wrong type throws a TypeError that Schema::hydrate()'s catch (Exception) cannot catch, so settings load 500s and every fragment schema is missing
- [[adding-format-to-a-property-is-a-breaking-schema-change]]: OpenRegister classifies adding `format` to a schema property as `constraint_tightened` and REFUSES the update with 409, so a UI hint like `format: textarea` makes every register import a breaking change; put presentation in the manifest's fieldOverrides instead
- [[an-agent-handed-an-empty-value-invents-one]]: An agent given an empty identifier does not stop; it invents a plausible one and reports success, and the run reads as clean
- [[an-empty-in-filter-returns-everything]]: An empty in: [] filter list drops out of the OpenRegister query string, so the query returns everything unfiltered; give a widget no source while its scope is loading or empty
- [[an-empty-object-property-must-be-omitted-not-nulled]]: OpenRegister refuses {}, [] AND null for a non-required object property; only OMITTING the key is accepted, and its own error message advises the null that fails.
- [[an-empty-string-enum-value-stored-as-null-failed-every-edit]]: OpenRegister stored \"\" as null, and a loose in_array(null, $enum) let an enum listing \"\" keep that null, so every later edit of the object failed \"must match the type: string\
- [[an-openregister-find-by-uuid-answers-a-row-of-another-schema]]: OpenRegister's find given a uuid falls back to every schema of the register, so a caller that needs one schema must check the row's @self.schema, or it silently works on the wrong kind of object.
- [[an-openregister-notification-rule-that-reaches-nobody-is-silent]]: OpenRegister's AnnotationNotificationDispatcher skipped a rule with zero recipients without any log, and declared groups ship empty, so on a fresh install group-addressed notifications do nothing
- [[an-openregister-schema-patch-empties-fields-it-does-not-name]]: PATCH /apps/openregister/api/schemas/{id} with only {authorization} also emptied the schema's 'required' list (ticket, lead on cloud, 18 Dec 2026); restoring required is a 'breaking' change that needs acknowledgeBreaking:true. Always send required (and diff against a backup) with a schema PATCH
- [[an-or-flow-switch-node-fires-every-exit]]: On 2026-09-22 an OpenRegister flow switch node fired ALL its exits at once: conditions on exits[] were not evaluated, so dossiq's Case behandeling sent a fresh case straight to the final status Gestrand
- [[an-or-lifecycle-transition-needs-the-callers-update-right]]: OpenRegister's TransitionEngine::resolveTransitionSubject loads the subject with the caller's rights and requires update, so a user who may only submit cannot run the submit transition; Ruben chose a system-context transition (decision 63)
- [[apphost-bootstrap-load-order-kills-listeners]]: Unguarded OpenRegister AppHost Bootstrap::register in an app's Application::register aborts on load order, silently killing ALL event listeners registered after it — doriath's audit trail recorded ZERO dispatched events
- [[apphost-routes-rejects-duplicate-names]]: openregister AppHost Routes::standard() rejects duplicate route names by `name` alone and ignores `postfix` — a legacy URL alias needs its own controller method, and getting it wrong takes the whole app's routing down
- [[bulk-save-was-40x-slower-than-single-save]]: OpenRegister saveObjects() cost 757ms PER ROW because its create-vs-update probe called MagicMapper::find() without register/schema, scanning every magic table
- [[cache-token-on-a-column-nobody-writes]]: A perf cache keyed on MAX(updated) silently deleted RESTRICT-protected data, because SchemaMapper never writes `updated` on an edit — and the same dead column was already breaking JSON-LD ETags
- [[calculations-resolve-references-as-the-saver-so-a-residents-save-nulls-them]]: OpenRegister's CalculationOnSaveListener used to resolve references under the saving user's rights, so a resident's (or anonymous) save nulled calculated fields; and the first file listing of an object saved the whole object, with no audit row and no version bump
- [[classexists-guard-at-register-silently-disables-features]]: A class_exists() feature-probe evaluated during an app's register() reports FALSE for a sibling app that is merely not loaded YET — the feature is silently lost for the whole request
- [[cold-postgres-connection-pays-for-every-magic-table]]: Each new Postgres connection pays 0.5-4 s the first time an OR query touches many magic tables (a UNION's planning, createSchema()); per-request PHP connections make every request cold; dbpersistent=true plus scoping the scan fixes it.
- [[concurrent-example-set-installs-drop-each-others-record-entries]]: Two example-set installs running at once each write the whole install record after every step, so the later writer erases the other run's entries and every later run recreates or collides with those objects.
- [[config-import-fans-out-to-every-app-listener]]: A register/config import seeds objects, which dispatch the full object lifecycle — so every installed app's listeners run. SystemOperationContext::isActive() exists to detect this and NO listener checks it.
- [[cross-app-semantic-references-adr048]]: Cross-app schema references by canonical semantic-type URI (ADR-048) — design, impl, gotchas
- [[decidesk-consultations-hub-and-or-virtual-source]]: decidesk consultations-engagement-hub SHIPPED+ARCHIVED; OR has NO virtual-schema-over-leaf yet (blocks action-items REQ-AI-DECK-006)
- [[dossiq-register-fragment-merger-lets-the-last-sorted-file-set-the-version]]: dossiq's RegisterFragmentMerger merges lib/Settings/register.d files in filename order and a later file's scalar replaces an earlier one, so a schema version bump in an earlier-sorted fragment is silently undone and instances never re-import.
- [[dossiq-register-fragments-need-their-schema-digest-entry]]: A dossiq PR that adds or changes a register schema fragment must regenerate the schema-digest file, or a PHP schema test goes red on development for everyone; the empty digest 4f53cda1... (SHA-256 of `[]`) is normal for fragments that only add to a schema defined elsewhere.
- [[example-set-install-runs-anonymous-so-scoped-reads-return-null]]: openregister:example-set:install runs under occ with no user, so any RBAC-scoped read in the installer (PartyService::find) returns null for a schema that refuses Anonymous, and the installer reports a misleading 'no object X to put the party on' or 'Party not found'.
- [[example-set-install-skips-what-its-record-already-holds]]: openregister:example-set:install treats anything already in its install record as done, so a changed declaration (changes, flows, tasks, counters, accounts) never reaches live and the report says 'already there' or 'written but not kept'.
- [[flow-board-test-with-a-case-must-be-a-dry-run]]: nextcloud-vue's flow board 'Testen met een zaak' started a real run (changing the case and sending mails) until a dry-run endpoint existed; OpenRegister PR #4753 adds POST /api/flows/{id}/dry-run.
- [[flow-suspend-resume-existed-with-one-consumer]]: OR's flow engine already had full suspend/resume — WaitNode was its ONLY consumer, and the documented signal path was unreachable AND permanently wedged its flow
- [[flow-sync-node-fans-out-per-item]]: Chained openconnector.synchronization-run nodes multiply combinatorially — 12 shards became 3,472 runs; put shard nodes in parallel off the trigger
- [[frag-hash-version-gate-is-a-coin-flip]]: ADR-037 folds an md5 of register.d fragments into the import version as `+frag.<hash>`, then gates with version_compare — so whether a genuine change imports depends on how two md5 hashes sort alphabetically
- [[hydra-gate-runner-aborted-on-unset-pr-body]]: hydra's run-hydra-gates.sh had TWO silent defects — 9 gates reported PASS WITHOUT RUNNING (cwd-dependent helper lookup), and unset HYDRA_GATE_PR_BODY aborted it so gates 49-57 never ran. Any pre-2026-07-17 gate run is near-worthless as evidence.
- [[hydra-has-no-database-repo-is-the-record]]: Hydra has NO database — the repo is the source of truth and the audit trail: an issue is always about an OpenSpec change, and hydra.json sits beside that change carrying the agents' stats and findings. OpenRegister is the ENGINE and lock/run ledger, never the store.
- [[idle-days-derived-from-self-updated-is-reset-by-every-system-resave]]: A 'days idle' figure computed from @self.updated can never show a stalled case once nightly rematerialise and the example-set refresh re-save every case; dossiq now stamps `case.lastActivityAt` instead.
- [[imported-openregister-flows-have-no-owner]]: Flows that arrive through an app's config import have no owner, so OpenRegister refuses to run them; before #4441 that refusal surfaced as an HTML 500 on Run now, and no screen offered the existing adopt endpoint
- [[install-hook-is-the-only-unconditional-repair-hook]]: NC skips BOTH pre- and post-migration repair steps on a first install; <install> is the only unconditional hook. 6 of 16 core apps declare no <install> at all, so their InitializeSettings register import is DEAD on every fresh instance. Verified in NC source 2026-08-12.
- [[large-db-slows-writes-and-audit-is-the-bulk]]: Identical inserts are 1.94x slower into a 516k-row table than an empty one (index maintenance) — and audit_trails is 28% of the DB from 34,681 rows with no retention
- [[list-is-not-an-openregister-action]]: A `list` key in a SCHEMA-level authorization block makes OpenRegister reject the schema and the importer SKIP it — while still answering HTTP 200 'Configuration imported successfully'. The REGISTER-level block accepts `list` harmlessly, which is what makes the mistake look safe.
- [[magicmapper-rbac-arg-bug]]: OR MagicMapper::getResolvedRegisterAndSchema passed stale 4/5-positional args to find() → TypeError 500 on files-attached endpoint
- [[mcp-bridge-drops-undeclared-descriptor-keys]]: OpenRegister's McpProviderBridge rebuilds each descriptor from a fixed key list, so any provider annotation not in PASSTHROUGH_KEYS is dropped between apps — and a fail-closed consumer reads the absence as maximum restriction, not as 'unset'.
- [[nc-in-list-1000-and-uncovered-find]]: NC QueryBuilder caps IN() at 1000 expressions (Oracle) — unchunked batches error every request; and SchemaMapper::find()'s uuid-OR-slug-OR-id lookup is index-uncovered
- [[nc-unified-search-magic-table-gap]]: RESOLVED 2026-06-27: NC top-bar unified search now returns OR magic-table objects — root cause was ObjectService injecting a default _register; fixed in openregister PR#234
- [[oc-sources-are-or-objects-not-a-table]]: OpenConnector has NO oc_openconnector_* tables — sources are OpenRegister OBJECTS resolved via ObjectService::find(), in register `openconnector` / schema `source` = oc_openregister_table_65_213; and flow state REFUSES a hand-driven node walk
- [[occ-runs-as-anonymous-so-every-objectservice-call-needs-flags]]: A console command has no user session, so ObjectService defaults to an RBAC check as Anonymous — it bit twice in one command, once AFTER files had already moved.
- [[openbuild-application-schema-slug-collision]]: OpenBuild app-creation wizard fails ('required vacancyId/candidateName/email') when another app's 'Application' schema collides with OpenBuild's own by slug
- [[openbuild-mcp-app-building-tools]]: Building OpenBuild virtual apps through OpenRegister's MCP works end-to-end; session-id handshake required; version-default/orphaned-schema bug
- [[openregister-answers-404-for-unreadable-403-for-unupdatable]]: OpenRegister convention: missing or unreadable object = 404 (do not reveal existence), readable but not updatable = 403, transition not allowed from the current state = 422; openregister #4242 aligned transitions
- [[openregister-audit-trail-mapper-drops-unknown-filters]]: OpenRegister AuditTrailMapper silently drops filters it does not know (tenant_id) and the audit trail has no tenant column, so a per-tenant audit export held every tenant's entries
- [[openregister-count-endpoints-disagree-with-the-list-total]]: OpenRegister's aggregation (count) endpoints read filters differently from the list endpoint: no isnull, no @self date keys, nested-only operator form and no inverse-relation filter, so badges, chips and tiles must count through the list endpoint's total.
- [[openregister-documentextractor-returns-image-paths-not-bytes]]: OpenRegister DocumentExtractor::extract(File) returns docx images as package paths, not bytes; a consumer needing image bytes must read them from the zip
- [[openregister-dotted-filter-on-a-reference-is-silently-misread]]: OpenRegister object search has no forward relation filter: a dotted key like `subsidieaanvraag.case=<uuid>` on a uuid property is read as `subsidieaanvraag IN (<uuid>)`, returning an empty list with no error; `_related` only filters rows pointing AT the object (17 Oct 2026)
- [[openregister-enforces-only-authorization-never-x-openregister-rbac]]: OpenRegister only reads a schema's `authorization` block; the older `x-openregister-rbac` (and `x-rbac-role` on transitions) is never read, so a schema that carries only that dialect has no enforced rule at all.
- [[openregister-hierarchy-parent-must-be-the-same-schema]]: OpenRegister refuses an x-openregister-hierarchy parent property that references a different schema (hierarchy.foreign-reference), and SchemasController answers 500 instead of the 422 the spec promises, so a config import drops the whole schema
- [[openregister-ignores-an-empty-list-filter-and-returns-every-row]]: OpenRegister drops a list filter whose value is an empty array, so `field[]=` with no values returns EVERY row instead of none; a token like @myGroups that resolves to [] must block the fetch, not send it
- [[openregister-import-requires-manage-on-the-register]]: OpenRegister import (list and campaign import) requires the manage action on the register, which also allows changing its schemas; adding manage to the register block makes it the baseline for every rule-less schema
- [[openregister-imports-register-objects-on-every-import]]: Objects inside an app's register JSON (and register.d fragments) are imported by OpenRegister on every install, upgrade and provision run, whatever the setup wizard chose; example data belongs in a mock descriptor, which OR imports only on request
- [[openregister-listener-refusal-is-always-422-and-reads-omit-empty-values]]: Four OpenRegister API behaviours that made a correct app look wrong: a listener veto is always HTTP 422, reads drop empty values unless _empty=true, a boolean false filter returns no rows, and updating an object you cannot read answers 404.
- [[openregister-name-fallback-ignores-subject]]: OpenRegister derives @self.name from name/naam/title/titel only, so a schema whose label is `subject` (pipelinq crmTask) shows its uuid in headings, activity and notifications until it declares objectNameField; relation values resolve only inside a {{ }} template
- [[openregister-ne-filter-drops-null-rows-use-ornull]]: A SQL `ne`/`notIn` filter on a magic table drops NULL rows; OpenRegister PR #4697 adds an `orNull` modifier in the operator bag, which the aggregation endpoint ignores.
- [[openregister-notification-recipients-cannot-exclude-the-actor]]: OpenRegister's x-openregister-notifications recipient kinds cannot leave out the person who made the change, the `field` kind reads object data not @self.owner, and notifications are sent from a background job, so they arrive only after the next cron (~3 min)
- [[openregister-number-columns-were-decimal-10-2-widen-in-the-upgrade-not-at-runtime]]: Until openregister #4968 (28 Oct 2026) every OpenRegister number property was stored as DECIMAL(10,2), silently rounding coordinates, rates and weights to 2 decimals; the fix widens columns once in an upgrade step, never at runtime on first use.
- [[openregister-object-files-are-owned-by-the-openregister-account]]: Before openregister#4316 an object's files lived in the saving user's home and every other reader got 200 with zero files; since #4316 (Oct 2026) the openregister account owns every object folder and file access follows the object's own read/update rights.
- [[openregister-omits-self-archived-until-an-object-is-archived]]: OpenRegister leaves the archived key off @self until an object is archived, so a visibleWhen of '@self.archived eq null' is false on every working object (undefined is not null) and hid seven daily dossiq actions; use op 'empty
- [[openregister-refused-null-in-nullable-nested-fields-until-2-1-36]]: OpenRegister up to 2.1.35 rejected null or empty values inside nested array-item fields even when nullable, so such objects could not be re-saved; fixed in #4296; objectNameField back-fill = re-save each object unchanged
- [[openregister-rejects-unknown-string-formats]]: OpenRegister checks a schema property's `format` against a fixed list on import and refuses the whole schema on an unknown one (\"Invalid string format\"); only `format: user` works for user pickers, other nc-vue pickers go through manifest fieldOverrides.widget
- [[openregister-related-row-subquery-must-use-the-table-prefix]]: OpenRegister's `_referenced`/`_related` row filter wrote raw SQL against openregister_table_<r>_<s> without Nextcloud's oc_ prefix, so it answered 500 (SQLSTATE 42P01) on any prefixed install; a table-exists guard passed while the query stayed broken.
- [[openregister-schema-import-saves-twice-and-schemamapper-find-serves-a-stale-copy]]: OpenRegister's schema import saves the in-memory entity a second time, and SchemaMapper::find() keeps a per-request cache that update() never refreshes, so a listener that re-reads the schema after the first save sees stale data and writes nothing.
- [[openregister-schemas-without-own-auth-ignored-the-register-block]]: Before openregister #4249 two RBAC checks read only the schema's own authorization block, ignoring the register-level fallback: NULL-organisation rows vanished for non-admins, and hasPermission treated the schema as open
- [[openregister-skips-an-import-on-a-stored-fingerprint]]: OpenRegister records `imported_config_<app>_version` and `_hash` in appconfig and fast-skips the register import when they match, so a second `occ upgrade` imports nothing even after the register file changed
- [[openregister-sorts-on-one-field-so-rank-order-needs-per-value-queries]]: OpenRegister sorts only by a field and a direction, so an enum rank such as 'urgent before high' cannot be requested; nextcloud-vue lists fetch each value in turn instead, which does not work for paged tables.
- [[openregister-translatable-properties-are-language-maps]]: A `translatable: true` property is stored as a language map ({\"nl\":\"...\"}) on newer rows and as a plain string on older ones; code that treats the value as a scalar sorts in two runs, leaves {{placeholders}} unfilled and shows nothing
- [[openregister-validates-before-the-creating-event]]: OpenRegister validates a new object before ObjectCreatingEvent fires, so a server listener cannot fill a required property; an nc-vue CnObjectListWidget create is a plain POST with no hook, so app-specific create paths need their own widget
- [[openregister-validates-required-before-the-creating-event]]: OpenRegister checks a schema's required fields inside ObjectService::saveObject BEFORE ObjectCreatingEvent fires, so a listener cannot fill a required field; every create path must send it, or the field stays optional and the listener stamps it
- [[or-action-registry-resolves-only-class-names-not-app-kebab-names]]: OpenRegister's lifecycle action registry cannot resolve a kebab-case action name an app registers, because the server container only routes OCA\\<App>\\ class names to the app container; declarations must name the class
- [[or-agentic-ai-mcp-tools]]: How OpenRegister's in-app AI chat calls app MCP tools (LLPhant), and 3 bugs fixed to make it work
- [[or-aggregation-dialect-silently-discarded]]: x-openregister-aggregations/calculations are validated wrong and silently discarded on the current OR build — even Meeting's \"proven\" quorum aggregations don't run; the log is the only tell
- [[or-annotation-placement-two-mechanisms]]: OR accepts x-openregister-* annotations via TWO mechanisms — hydrate() folds top-level keys by prefix; ANNOTATION_VOCABULARY gates elsewhere. Top-level placement is NOT presumptively a phantom.
- [[or-app-register-config-and-magic-tables]]: OpenRegister magic-table storage, the register-config-mismatch bug that empties app dashboards, and the 4K screenshot method
- [[or-application-schema-drops-unknown-write-fields]]: OpenRegister SILENTLY DROPS properties the schema does not declare — openbuild's rollback wrote manifest+version to two non-existent fields and restored nothing for months
- [[or-authorization-conditions-that-resolve-to-nothing-widen-to-everything]]: In OpenRegister access control a condition that resolves to nothing, is unparseable or is unqualified fails open; every such path must refuse or emit an explicit FALSE (Sep 2026 fixes)
- [[or-before-2-1-36-rejects-null-in-nullable-array-item-properties]]: OpenRegister before openregister #4296 (v2.1.36-unstable.20261004) did not widen nullable properties inside array items, so older instances refuse a null there; check the instance's OR version first
- [[or-broker-hostlocked-proxy-cannot-be-injected]]: OpenRegister's `github` broker credential is a host-locked PROXY credential — resolveInjectable() returns NULL (a routing signal, not a denial) so no app gets its token; the way past it is to let the broker FETCH server-side, and the no-git-history objection applies only to the tree being diffed
- [[or-bulk-save-side-effects-were-dead]]: OR bulk saves wrote zero audits/events for months — classification gated on keys the mapper never returns; plus listener-deferral and seal-order lessons
- [[or-cross-app-schema-slug-collision]]: OpenRegister resolves schemas by GLOBAL lower(slug); a generic slug collides with another app's schema
- [[or-crud-update-is-15x-a-create]]: OR UPDATE costs 15x a create and DELETE 6x — 716/595 statements vs 251, all repeated register/schema resolution; search is FREE. Measuring only creates led me to defer the wrong fix
- [[or-custom-scope-veto-ordering]]: OR PermissionHandler custom-scope listener veto was ordered AFTER the default-open 'authenticated' grant — so the veto was dead on exactly the unconfigured-schema case it exists for. Fixed by reordering (or#2025).
- [[or-dbal-external-register-wiring]]: How to wire an OpenBuild app to a live external Postgres via OR's DBAL virtual-register Source; two gaps found
- [[or-dbal-query-backed-schema-and-snakecase-filter]]: OpenRegister DBAL external-register — two changes (2026-07-23) — query-backed virtual schemas (view-of-tables) + snake_case filter fix
- [[or-declarative-cross-object-calc-refs]]: OpenRegister calc engine now resolves cross-object @ref/@aggregate + sha256 declaratively — how to use it, gotchas, and the open operator-filter gap
- [[or-declared-group-provisioning]]: OR now creates the NC groups a configuration declares (PR #2449). The OAS slot securitySchemes...scopes already existed but was WRITE-ONLY — OasService emitted it, nothing ever read it, ExportHandler never emitted it at all. Groups stay free-form/unprefixed; create-only, never seeds members.
- [[or-deleteobject-is-a-soft-delete]]: OpenRegister deleteObject() sets _deleted rather than removing the row, so count(*) on an OR table includes deleted objects and a successful delete looks like a no-op
- [[or-dsar-two-erase-paths-guarded-vs-unguarded]]: OpenRegister has TWO public AVG-erase entry points with opposite safety: DsarService::eraseObjectsForSubject is UNGUARDED (ignores legal holds/retention); Gdpr\\DataSubjectRequestService::erase is GUARDED. Consume the guarded one; don't reinvent the guard.
- [[or-empty-authorization-block-is-open-omission-closes]]: An OpenRegister schema with no authorization block is OPEN for update — any authenticated user can rewrite any object. A non-empty block closes an action by OMITTING it, which reads like an unfinished block.
- [[or-entity-missing-hydrate-silent-dataloss]]: OR schema-versioning entities lacked hydrate() → Entity::__call threw, every write swallowed by try/catch → audit trail had 0 rows since the feature shipped
- [[or-event-deferral-built-but-zero-fleet-adoption]]: OR's async listener-deferral contract is fully built (17/17 tasks, lib/Service/Deferral/) but only 3 openregister listeners use it and ZERO of the 63 cross-app listeners do — 84 listeners wake on every object write fleet-wide
- [[or-extend-response-contract]]: OpenRegister _extend contract Ruben set in January 2026: _schema/_register/_names land once in the root @self indexed by id, extended objects only when asked, fetched in one batched call
- [[or-facet-bucket-labels-must-not-be-looked-up-one-by-one]]: OpenRegister's `_facets=extend` took 66 s on dossiq cases because each facet bucket was re-resolved with a per-uuid name lookup that scans every magic table and never caches misses.
- [[or-fileservice-needs-objectentity-not-string-id]]: OR FileService addFile/getFiles/getFile need a resolved ObjectEntity (or numeric registerId), NOT a bare object-UUID string — a string id silently yields 502 on upload / empty listing / dead download
- [[or-find-ignores-set-schema-so-uuid-lookups-cross-types]]: OpenRegister's ObjectService::find() ignores setRegister()/setSchema(); without register/schema arguments it matches id, uuid, slug or uri across every schema, so a uuid lookup can return an object of another type
- [[or-find-register-schema-args-do-not-scope]]: ObjectService::find(id, register:, schema:) does NOT scope when id is a uuid — it resolves cross-table; this made HermiqFlowResolver claim EVERY OR flow and silently drop fields
- [[or-findall-limit-zero-and-nested-filters]]: OpenRegister findAll(): limit=>0 returns ZERO rows (not unlimited), dot-path nested filters match nothing, and rows are ObjectEntity (not arrays)
- [[or-flow-node-config-contracts]]: Four OpenRegister flow-node config contracts that fail SILENTLY when authored wrong — filter conditions are JsonLogic, delete must match exactly one row, source auth lives in configuration.headers, and a template inside a string returns the raw typed value
- [[or-has-no-deleted-only-lens-and-the-all-tables-scan-pages-before-filtering]]: OpenRegister has no 'deleted only' list lens; `_includeDeleted=true` returns live and deleted rows together, and findDeletedAcrossAllMagicTables scans every table and cuts to one page before the app filters, so a deleted case behind 50 other deleted objects is never listed and the call takes 20 to 32 s.
- [[or-lifecycle-dialect-drift-silently-ignored]]: x-openregister-lifecycle annotations using initialState/states/default instead of the canonical `initial` are SILENTLY IGNORED — the status workflow never applies (orphaned-capability class)
- [[or-lifecycle-guards-and-actions-run-on-update-only]]: OpenRegister's LifecycleValidationListener and LifecycleActionListener return early when there is no old object, so on create no requires guard and no lifecycle action runs
- [[or-lifecycle-listener-enforces-nothing-without-a-declared-lifecycle]]: OpenRegister's lifecycle listener returns early for a schema that declares no x-openregister-lifecycle, so a direct saveObject of status skips every transition guard, action and status record
- [[or-magic-table-scan-n1]]: A bare-UUID object lookup scanned EVERY magic table (1,010 queries per lookup) — fixed with a chunked metadata-only UNION (or#376)
- [[or-magicsearchhandler-datetime-drift]]: FIXED (OR #345, merged 2026-07-12): OR had THREE copies of row→object hydration; the one findAll() actually uses (MagicSearchHandler) never applied date-time normalisation — so ANY object with a populated format:date-time was un-editable through the UI in EVERY app (400 on save).
- [[or-mcp-provider-fqcn-discovery]]: OR discovers a per-app MCP IMcpToolProvider by FQCN convention, not the service alias
- [[or-mdm-trust-and-repair-step-writes]]: Trust config = OR MDM survivorship, NOT Doriath. OR shipped trust_configuration_register.json with no importer. Repair steps cannot write OR objects without _rbac:false, and CANNOT update system-owned objects at all (folder guard).
- [[or-metadata-filters-must-be-nested-under-self]]: OR findAll() metadata filters must be a NESTED @self array — bare 'owner' AND dotted '@self.owner' both degrade to a property filter and silently return zero rows
- [[or-nested-dotpath-filters-return-zero]]: OpenRegister dot-path filters on nested JSON silently return total:0 — any key you must RESOLVE BY must be a top-level schema property, never inside metadata
- [[or-nested-object-rejects-empty-and-null]]: OpenRegister rejects BOTH {} and null for a nested (array-item) object property — omit the key; narrowing importer-rejected unions to bare type breaks compiled artifacts that emit null
- [[or-object-create-runs-301-queries]]: OpenRegister's ObjectsController::create logs "executed 301 queries" for ONE object — e2e fixture creation is the hidden cost that makes suites look flaky
- [[or-object-create-schema-fanout-and-union-planning]]: OR object create 13.7s -> 1.28s: the cost was NOT storage — 96% of schema reads came from DocuDesk's listener, and the 2,728-table union was reached via a widened fallback
- [[or-object-fields-leak-secrets-to-any-user]]: A secret in ANY OpenRegister object field is readable in cleartext by any authenticated user via the generic object API — controller-side redaction is bypassed, and the value also lands in the audit trail where rotation cannot remove it
- [[or-object-file-attach-and-patch-contract]]: Attaching a file to an OR object + setting a ref: POST /files takes JSON {name,content} (NOT multipart); update a single field with PATCH (PUT is full-replace and 400s on missing required props)
- [[or-object-file-tags-are-visible-system-tags-that-flood-admin-activity]]: OpenRegister creates a visible, user-assignable Nextcloud system tag (`object:<uuid>`) for every object that has files, and Nextcloud announces every new tag to all admins, so admin activity feeds and the Files tag picker fill with noise; since openregister #4687 (19 Oct 2026) new ones are hidden, existing ones stay visible.
- [[or-objectservice-findall-signature-and-fake-drift]]: OR ObjectService::findAll takes ONE $config array — the old named-arg form throws; 68 dead call sites hid for months because hand-rolled test fakes declared the OLD signature
- [[or-per-object-authorization-leaks-on-list]]: OpenRegister per-object `_authorization` action overrides are honoured on find and IGNORED by both list emitters — denied object is returned by list
- [[or-presave-setmodifieddata-replaces-earlier-listeners]]: OpenRegister ObjectCreating/UpdatingEvent::setModifiedData() REPLACES what an earlier pre-save listener set; two listeners on one schema silently drop each other's stamps unless each merges getModifiedData().
- [[or-property-authorization-exempts-superusers]]: OpenRegister property-level authorization is bypassed unconditionally by Nextcloud superusers, so no property rule can make a field flow-owned
- [[or-public-object-create-and-anon-ratelimit]]: How to make an OpenRegister object publicly creatable (anonymous) with NC-native rate limiting + CORS, and the RBAC 'authenticated' PHP/SQL asymmetry
- [[or-register-import-union-merge]]: OpenRegister register import unions duplicate schema definitions across config files, corrupting required/properties
- [[or-register-import-via-repair-step]]: Apps that need to import their OR register descriptor on install/upgrade must use a Repair step, not a Migration — NC's lifecycle loads peer apps' autoloaders AFTER migrations
- [[or-saveobject-put-semantic-nulls-omitted]]: OpenRegister ObjectService::saveObject() is PUT-semantic — a partial update payload NULLS every schema property you omit (silent data loss). Carry all existing fields forward on any partial write.
- [[or-schema-import-oneof-inline-abort]]: An inline oneOf/allOf/anyOf constraint in an app's register aborts the ENTIRE OR schema import with a TypeError — silently freezing that app's schema evolution
- [[or-schema-save-breaking-change-gate]]: OR schema PUT 409s on breaking changes (add enum / new related-object constraint) unless ?acknowledgeBreaking=true; the CnSchemaFormDialog save flow doesn't send it.
- [[or-searchobjectsbyslug-returns-objects]]: OR's searchObjectsBySlug() returns ObjectEntity OBJECTS keyed by `id`, not arrays keyed by `uuid` — an `is_array($app)` guard is never true and silently fails open/closed
- [[or-seed-cli-gotchas]]: Why OpenRegister seed/repair steps silently no-op on CLI/automated installs — RBAC, id-hydration, availability
- [[or-ships-records-management-consume-not-rebuild]]: OpenRegister ships a FULL Archiefwet stack (selectielijsten, destruction+certificate, holds, MDTO-XML, SIP/BagIt, e-depot) — consume it; and `_retention` is a transient TTL view, NOT the Archiefwet field
- [[or-status-lifecycle-guard-null-transition]]: OpenRegister status lifecycle guard blocks null→status on UPDATE; only creation can set an initial status
- [[or-store-registry-ssrf-guard-use-local]]: OpenRegister's store refuses localhost/private registry URLs (SSRF guard), so a demo box cannot be its own registry over HTTP; use registry_url \"local\
- [[or-system-operation-context]]: OpenRegister SystemOperationContext — scoped RBAC elevation for user-less app writes (config import, repair steps, webcron listeners)
- [[or-tableexists-and-bare-uuid-n1]]: Two OR slowness N+1s — IDBConnection::tableExists() rescans information_schema per call, and getFile()/find() by bare UUID scans every magic table.
- [[or-toolwhitelist-function-vs-tool-id]]: OR's ToolRegistryFacade::listTools matched toolWhitelist per TOOL not per FUNCTION — silent zero-grant AND silent over-grant; plus hermiq's empty-resolved-ids = ALL TOOLS escalation
- [[or-update-delete-unscoped-uuid-lookups]]: OR update resolved the same UUID FOUR times across every magic table before doing any work; delete twice — 2.2s of a 2.8s update was five unscoped find() calls, one of them a post-save unlock that had nothing to unlock
- [[or-writeonly-render-boundary]]: OpenRegister writeOnly render-boundary — the full contract, the TWO strip paths, nested dot-paths (x-openregister-writeonly-paths), and every trap that made a 'fixed' leak stay live
- [[orphaned-capability-defect-class]]: Orphaned capability = implemented + spec says done + tests pass, but NOTHING invokes it → feature 100% dead while app looks healthy. 55 found fleet-wide. Now caught by hydra gates 56/57.
- [[parallel-branches-must-not-share-a-register-version]]: When several open branches bump the same app register or schema version (dossiq register 0.20.x, case schema 1.4x.0), the later merge must take the next number that no open branch and no development claims, or OpenRegister skips re-importing the change on instances already at that number
- [[procest-or-saveobject-drift]]: procest had app-wide register-first saveObject drift (now fixed); ZGW Newman baseline failure counts to avoid false-regression alarms
- [[property-read-rules-leaked-through-relations-self-and-facets]]: OpenRegister property-level read rules removed a field from the object body but the same value still reached anonymous callers through @self.relations, the @self name/description/summary/image copies and explicit _facets (9 of 12 calls leaked; fixed openregister#4237)
- [[publish-is-rbac-not-self-published]]: Anonymous publication in OpenRegister/OpenCatalogi is RBAC (publicatiedatum<=$now + public group), NOT the deprecated @self.published predicate
- [[register-baseline-public-is-not-anonymous-access]]: public' in a register/schema authorization block does NOT mean anonymous callers can read the data — measured, anonymous gets 0 rows from the OR object API even from schemas that explicitly grant public read. Don't escalate an IDOR finding to 'unauthenticated exposure' without probing.
- [[registerd-fragment-objects-go-live]]: components.objects[] in a register.d fragment creates LIVE OR objects on the next repair run — seed/example fixtures belong in the change folder
- [[scholiq-env-and-or-gotchas]]: OpenRegister register-import / schema-slug / seed-data conventions + scholiq env gotchas learned fixing the import
- [[seeded-refs-are-slugs-so-uuid-filters-render-empty]]: A widget filtering child rows by the parent UUID finds nothing when the rows were seeded — OR's importer stores $ref values as raw slugs; the widget renders an empty shell, not an error
- [[shillinq-aggressive-schema-merge]]: shillinq aggressive schema-merge (Order/Contract/Invoice/GL/Project primitives) + reusable OpenRegister allOf/composition techniques
- [[shipping-an-openregister-flow-from-a-leaf-app]]: A flow seeded as a register object returns 201 and can NEVER run; ship it as x-openregister-flows on a schema. Plus the five traps that follow.
- [[swc-register-changes-need-forced-import]]: occ upgrade does NOT apply softwarecatalog register schema changes — new schemas/fields ship dead to existing installs; only a FORCED import applies them
- [[the-id-filter-is-inert-on-openregisters-object-list]]: OpenRegister's object list ignores an `id` filter and returns EVERY row, so a widget scoped by id silently lists the whole table; array-property filters DO work by containment, and a scalar written into an array property is refused with 400.
- [[the-openregister-organisations-index-lists-only-the-users-own-organisations]]: GET /api/organisations returns only the organisations the signed-in user belongs to, so a partner (someone else's organisation) never appears; /api/organisations/search lists all.
- [[two-sibling-endpoints-with-opposite-filter-grammars]]: OpenRegister's objects and aggregations endpoints spell filters oppositely, and each answers the other's shape with a confident wrong number
- [[undeliverable-subscription-stalls-every-object-write]]: One active event subscription pointing at an unreachable sink serialised EVERY object write on the instance; plus objects live in sharded per-register/schema tables, not oc_openregister_objects
- [[visible-false-hides-a-property-from-every-surface]]: `visible: false` on an OpenRegister schema property removes it from the form, the data widget AND the table, and it is evaluated BEFORE any include whitelist, so a manifest that names the property renders a blank cell
- [[write-only-capability-listed-by-a-narrower-set]]: A create path and its list path keyed off different type sets makes a capability WRITE-ONLY — mintable, invisible, unrevocable. Found in OR object sharing 2026-08-03.
- [[x-property-rbac-is-read-by-no-openregister-code]]: x-property-rbac on an OpenRegister schema is a decoy: no code reads it (openregister#4064); scope rules must go in the enforced authorization conditional-match grammar
- [[search-architecture]]: OpenRegister Search Architecture

<!-- MEMBERS:END -->
