---
name: hub_blast-radius
description: "Blast radius of renames, retirements and references: app ids, slugs, schemas, surfaces, counting collisions"
metadata:
  type: reference
  node_type: hub
  visibility: public
---
# Blast radius and references

**Belongs here:** what else breaks when you rename, move or retire something, and how to find every reference.
**Not here:** git-level moves → [[hub_git-safety]]

Moved out of MEMORY.md 2026-08-28 to keep the index under its load limit. These
are all "the reference looks fine and resolves to nothing" shapes.

- 🔴🔥**A SUBMODULE WITH NO `.git` FILE ANSWERS AS ITS PARENT** → [no-git-file](reference_a-submodule-with-no-git-file-answers-as-its-parent.md).
- 🔴🔥**A CARET PROVES NOTHING — `package-lock.json` decides what installs** → [ncvue-release](reference_merging-nextcloud-vue-to-development-does-not-release-it.md). nc-vue publishes only from `main`/`beta`.
- 🔴🔥**A SINGLE-WORD TITLE HIDES A SLUG MISMATCH** → [slug-mismatch](reference_a-single-word-title-hides-a-slug-mismatch.md).
- 🔴🔥**A QUERY OVER STORED ROWS CANNOT SEE A GENERATOR** → [rows-vs-generators](reference_a-query-over-stored-rows-cannot-see-a-generator.md).
- 🔴🔥**A NEW CONSTRUCTOR ARG BREAKS POSITIONAL CALLERS ONE SLOT *LATER*** — the TypeError names the NEXT argument → [ctor-shift](reference_a-new-constructor-argument-fails-one-slot-later.md).
- 🔴🔥**A CSS CLASS IS A PUBLIC CONTRACT** → [class-rename](reference_a-css-class-rename-in-a-shared-lib-breaks-consumers-silently.md).
- 🔴🔥**A URL `{placeholder}` IS THE BINDING KEY** → [placeholder-binding](reference_a-url-placeholder-name-is-a-binding-key.md).
- 🔴🔥**A DECLARED SCHEMA WITH NO WRITER IS NOT A MIGRATION TARGET** → [no-engine](reference_a-schema-without-an-engine-is-not-a-migration-target.md).
- 🔴🔥**A "CANONICAL" REFACTOR IS A BEHAVIOUR CHANGE** → [apphost-bootstrap](reference_apphost-one-call-bootstrap-clobbers-leaf-services.md) · **A SHARED SERVICE'S LEFTOVER CONTEXT HIJACKS THE NEXT CALLER** — 4 fixes in, `setRegister()` was still open and took portaliq's whole public site down → [service-context-leak](reference_shared-service-context-leaks-between-callers.md). 🔑pass the schema ENTITY.
- 🔴🔥**THE STRING A USER READS IS NOT THE VALUE THE SYSTEM STORES** → [display-vs-stored](reference_display-string-is-not-the-stored-value.md).
- 🔴🔥**A WORKING REMOTE URL IS NOT THE CURRENT REPO NAME** → [remote-not-name](reference_a-working-remote-url-is-not-the-current-repo-name.md).

## Still in the index (too load-bearing to move)

- APP-ID RENAME — read all five: [cross-app-id](reference_a-cross-app-id-reference-is-a-runtime-lookup.md) · [dev-vs-beta-ids](reference_development-and-beta-disagree-on-every-app-id.md) · [channel-inventory](reference_the-app-id-channel-inventory.md) · [appid-preferences](reference_an-app-id-rename-orphans-per-user-preferences.md) · [or-app-attribution](reference_x-openregister-app-is-load-bearing.md).
- No fleet app declares an `<app>` dependency in `info.xml`, yet all need openregister at runtime.

## Moved from MEMORY.md (2026-08-29 compaction)

- 🔴🔥**APP-ID RENAME — READ ALL FIVE.** → [cross-app-id](reference_a-cross-app-id-reference-is-a-runtime-lookup.md) · [dev-vs-beta-ids](reference_development-and-beta-disagree-on-every-app-id.md) · [channel-inventory](reference_the-app-id-channel-inventory.md) · [appid-preferences](reference_an-app-id-rename-orphans-per-user-preferences.md) · [or-app-attribution](reference_x-openregister-app-is-load-bearing.md).

## Moved from MEMORY.md 2026-09-05 (verbatim, still linked)

- 🔴**AN UNUSED DECLARED DEP HOISTS**: dossiq's unbundled `apexcharts` meant a dependabot major would move nc-vue's chart engine → [unused-dep-hoists](reference_a-declared-dependency-that-is-never-bundled.md). 🔑`npm ls <pkg>` before any UI-lib bump.
- 🔴🔥**`prune-retired`'s GUARD FAILED OPEN**: counted 0 (RBAC under occ + unlinked schema) then deleted 2; and handled ONE row per (app,slug) → [prune-open](reference_prune-retireds-guard-failed-open-under-occ.md).
- 🔴**gate-106 refuses a NEW cross-app slug claim** from a recorded baseline → [gate-106](reference_gate-106-cross-app-schema-slug.md). 🔑a new gate needs a planted/clean fixture; `.github` bases on **main**.

## Moved out of the MEMORY.md index 2026-09-08

The index hit its size budget. These entries are verbatim what it used to say; the linked reference file is always the fuller account.

- 🔴🔥**A SLUG RENAME HAS NINE HIDING PLACES, RETIRING A SCHEMA SIX**; the import never removes the old row; `ci-seed.sh` exits BEFORE playwright (missed 4×) → [nine-places](reference_renaming-a-schema-slug-has-nine-hiding-places.md) · [six-places](reference_retiring-a-schema-has-six-places-to-follow-it.md) · [not-the-urls](reference_a-schema-rename-that-moves-the-declaration-but-not-the-urls.md) · [seed-slug](reference_the-seed-required-schema-list-is-a-slug-renames-ninth-hiding-place.md) · [decoys](reference_a-slug-rename-hides-in-array-keys-and-decoy-vocabularies.md). 🔑grep case-insensitively; slugs ≤36 chars; `contract` is also a GDPR basis.
- 🔴🔥**RETIRING A SURFACE LEAVES A STALE E2E, A DEAD LAYOUT KEY AND ITS CSS** → [retired-leaves-two](reference_a-retired-surface-leaves-a-stale-e2e-and-a-dead-layout-key.md) · [css-left-behind](reference_a-retired-surface-leaves-its-css-behind.md). 🔑READ `error-context.md` FIRST.
- 🔴🔥**CONSOLIDATE-VS-NAMESPACE TURNS ON A SHARED IDENTITY KEY** (bsn, kvkNumber), not field count → [identity-key](reference_a-shared-identity-key-decides-consolidate-vs-namespace.md). 🔑`email` is too weak.
- 🔴🔥**THE SCHEMA COLLISION COUNT WAS WRONG 3 WAYS: 40→35→27→24** → [collision-count](reference_counting-schema-collisions-was-wrong-three-times.md). 🔑read the `slug` FIELD, not the key.
- 🔴🔥**A WRONG MEASUREMENT BEATS NO EXEMPTION LIST ONLY IF IT IS RIGHT**: excused 4 apps → [wrong-measurement](reference_a-wrong-measurement-is-worse-than-a-short-exemption-list.md). 🔑prefer the VISIBLE failure.

🔴🔥**THE DENOMINATOR IS WHAT YOU GET WRONG, NOT THE MEASUREMENT**: a fleet gate's false-positive rate was measured 3 times on repos that could not exhibit the class claimed; baseline 60 → 63 → published as a correction → [[the-denominator-is-the-thing-you-get-wrong-not-the-measurement]]. 🔑a suppression scoped too widely under-reports exactly where someone documented the gap.

🔴🔥**REGISTER SLUGS ARE DOCUMENTED AS FROZEN AND INTEGRIQ RENAMED ITS OWN**: a consumer pinned to the old slug reads ZERO rows silently → [[register-slugs-are-documented-as-frozen-and-integriq-renamed-its-own]]. 🔑the rule that hid it came from a stale DOCBLOCK, not from code.

🔴🔥**ANCHOR A SCRIPTED RENAME ON THE *REGION*, NOT THE TOKEN.** Renumbering a
gate 114 → 115, an agent anchored on the token `gate-114` (reasoning that
`ADR-114` would not match, which was true) and rewrote **three lines belonging to
a different gate** that legitimately printed `[gate-114]` in its own census
output. That gate would have shipped printing another gate's number.

```
[gate-114] header-action-budget: base=5 head=6 delta=+1   ->   [gate-115] ...
```

🔑 **The correct form walks the file tracking which block each line sits in and
rewrites only inside your own**, then audits BOTH directions: every new token is
inside your region, and no old token is stranded there.

⚠️ The agent made this **while announcing it had avoided exactly this error**,
having warned three other agents about it the same day. A short anchor that is
provably unique in one sense (`gate-` vs `ADR-`) can still be ambiguous in the
sense that matters (whose block is it in).

🔑 It was caught by the *other* gate's own test — *"no base/head/delta line on
stdout"*, *"a PASS here is indistinguishable from a ratchet that ran"* — and
confirmed as self-inflicted by running that suite against pristine `main` (exit
0) and the branch (exit 1) before assuming.

⚠️ **A SEQUENTIAL RENUMBER MUST RUN IN DESCENDING ORDER.** Renumbering arms
5→8 … 8→11, a first pass applied `5→8` **before** `8→11`, so it renamed the arm
it had just created and lost one. Its own post-condition caught it; descending
order fixed it. Same family as the region-versus-token error above, hit from the
inside an hour later by a different agent.

🔑 **The product of two independent changes is the square neither tested.**
Merging "read a second tag type" with "open two more directories" produced a case
nothing covered: the second tag inside a newly opened directory. The issue had
predicted it in as many words. **After merging two changes that each widen a
different axis, test the corner.**

- 🔴🔥**FIRST SIGHTING IS NOT WHERE A VALUE LIVES** (2026-09-19, dossiq#3033) → [first-sighting](reference_first-sighting-is-not-where-a-value-lives.md). A deduplicating collector keyed by string VALUE reported the file it first saw each string in, so a mock register that sorts first was credited with 82% of the uncovered l10n strings and **hid a fix worth 121 behind an apparent 5**. 🔑a `type: mock` descriptor's schemas are NEVER imported (`objectsOnly()` unsets them), and a schema `title` is invisible to the importer, so changing one without moving `version` silently skips the schema. Never pin a version literal in a test; assert the floor.
- 🔴🔥**A DEDUPE INDEX OVER ONE REPO PLANS WORK THE OTHER REPOS ALREADY SHIPPED**: 3 of 60 learniq-round changes existed in portaliq/openregister → [dedupe-all-repos](reference_a-dedupe-index-over-one-repo-plans-work-the-other-repos-already-shipped.md). 🔑index every target repo's specs AND archive first.
- 🔴🔥**SQUASHING MIGRATIONS: TAKE THE SCHEMA FROM `occ db:schema:expected --sql`, NOT THE LIVE DB** → [squash-migrations](reference_consolidating-migrations-and-renaming-tables.md). 🔑Doctrine reconciles INDEXES but NOT pg sequences/PKs; unknown tables are EXCLUDED from the diff so DROP them; migrations DO take constructor DI. (moved from MEMORY.md 2026-09-28)

## Moved from MEMORY.md on 2026-10-07
- 🔴**A WIDGET DELETED FOR ITS LOOKS TOOK ITS MOUNT-TIME WRITE WITH IT** (the requester projection back-fill); a squash-merged PR is not a merged branch; `checkout --theirs` takes the WHOLE file → [deleted-side-effect](reference_a-deleted-widget-can-take-a-side-effect-with-it.md).

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (57)

- [[a-shared-library-look-change-must-keep-every-other-apps-default]]: A nextcloud-vue change made to match one app's board must leave every other app's current look unchanged by default; the new look is an opt-in setting the target app switches on, and the PR runs every spec that uses the changed component.
- [[launchpad-app-id]]: LaunchPad app id was renamed mydash→launchpad (2026-06-23, full rebrand); publishing now = NEW App Store listing + new cert + throttle slot (accepted tradeoff)
- [[mydash-retired-renamed-launchpad]]: mydash is retired — the app is called launchpad everywhere; the mydash repo is archived
- [[a-cross-app-id-reference-is-a-runtime-lookup]]: Renaming another app's id in your code points a duck-typed lookup at a name nothing answers to — the integration silently no-ops instead of erroring
- [[a-css-class-rename-in-a-shared-lib-breaks-consumers-silently]]: nextcloud-vue 2.15.0 renamed the canvas node class, breaking three apps' E2E and silently killing an error-styling rule — nextcloud-vue#752
- [[a-dashboard-widget-id-is-a-frozen-identifier]]: Nextcloud's Dashboard stores each user's layout by widget id, so renaming a widget id in an app-id sweep silently removes the widget from every user's dashboard; pin it with a test
- [[a-declared-dependency-that-is-never-bundled]]: dossiq declared apexcharts, imported it nowhere, and dependabot kept offering majors; the hoisted direct dep would have dragged nc-vue's chart engine onto a major it does not pin
- [[a-dedupe-index-over-one-repo-plans-work-the-other-repos-already-shipped]]: learniq round 1 (2026-09-26): the change plan's dedupe index covered learniq's specs only, so three of the 60 planned changes were already shipped in sibling repos: portaliq's writer cross-ref guard (#607, merged 09-18), OpenRegister quiet-hours delivery windows with a critical bypass (archived 07-13), OpenRegister signed outbound webhooks with retries and a log. Lanes found them by grep before building. Index every target repo's specs AND archived changes before a cross-repo plan.
- [[a-deleted-widget-can-take-a-side-effect-with-it]]: Removing a card for its visuals silently removed the data back-fill it ran on mount (dossiq InitiatorSection wrote the requester projection); check what a component WRITES before deleting it, and what a merged PR's squash actually carried
- [[a-docusaurus-nl-page-override-replaces-the-english-page-whole]]: On conduction.nl a page under i18n/nl/docusaurus-plugin-content-pages replaces the English page entirely, so a component added to src/pages never reaches the Dutch site; the NL contact and support pages had no forms at all
- [[a-new-constructor-argument-fails-one-slot-later]]: Inserting a constructor parameter breaks positional call sites one slot LATER, so the type error names the wrong argument — grep every construction site before changing a signature.
- [[a-property-name-is-rarely-only-that]]: Renaming a schema property safely means refusing every name that is also a slug, a method, an enum value, a config key, a CSV header, a facet dimension or a wire field — the guards that survived tranche 2
- [[a-query-over-stored-rows-cannot-see-a-generator]]: Measuring blast radius by counting existing rows misses the code that creates them — the measurement was real diligence and still answered the wrong question
- [[a-retired-surface-leaves-a-stale-e2e-and-a-dead-layout-key]]: Retiring a menu entry leaves both a stale e2e assertion and a menu-layout key that points at nothing and can never report
- [[a-retired-surface-leaves-its-css-behind]]: A component that moves a feature elsewhere often leaves the old BEM classes as dead CSS, so an e2e selector still matches a rule and the failure reads as a rendering fault rather than a retirement.
- [[a-schema-rename-that-moves-the-declaration-but-not-the-urls]]: Namespacing a colliding schema slug moved the declaration and the repair step but not the nine frontend URLs, breaking the page in production
- [[a-schema-without-an-engine-is-not-a-migration-target]]: Move X to app Y" assumes Y can host X — measure the target before planning the move, because a declared schema with no writer is a description of a capability, not the capability
- [[a-shared-identity-key-decides-consolidate-vs-namespace]]: Counting shared fields got four of twenty schema collisions backwards; what decides it is whether the shared fields identify the record (bsn, kvkNumber, contractNumber).
- [[a-single-word-title-hides-a-slug-mismatch]]: OpenRegister matches the schema URL segment against lower(slug) — it does NOT slugify — so a PascalCase title resolves only when the title is one word; every multi-word one 404s, and the single-word case makes the pattern look correct
- [[a-slug-rename-hides-in-array-keys-and-decoy-vocabularies]]: Fifteen schema-slug renames in one night; the sites that escaped were local array keys spelled like the slug, and words like contract that are also a GDPR lawful basis.
- [[a-submodule-with-no-git-file-answers-as-its-parent]]: opencatalogi lost its .git pointer file, so every git command run there silently reported the SUPERPROJECT's remote, branch and 5,642 dirty files — and 67 tracked files were missing with nothing to notice.
- [[a-url-placeholder-name-is-a-binding-key]]: Nextcloud binds controller args by PARAMETER NAME, so a renamed method param with an un-renamed {placeholder} makes the route answer HTTP 400 forever — and gate-6 route-reachability cannot see it
- [[a-working-remote-url-is-not-the-current-repo-name]]: A git remote keeps working after a GitHub rename because GitHub redirects, so `git remote get-url origin` reports the OLD name while looking healthy; resolve the canonical name via `gh repo view --json nameWithOwner`, and never derive one host's repo slug from another's.
- [[an-app-id-rename-orphans-per-user-preferences]]: Renaming a Nextcloud app's <id> silently reverts every per-user preference to its default — no error, no log — because oc_preferences is namespaced by app id
- [[apphost-one-call-bootstrap-clobbers-leaf-services]]: AppHost Bootstrap::register() also registers SERVICES, so an app shipping its own SettingsService gets a TypeError — hand-rolled controller aliasing is correct, not debt
- [[archiving-an-openspec-change-breaks-every-e2e-citation]]: Archiving an openspec change moves its spec files under openspec/changes/archive/, so every @e2e citation naming the pre-archive path resolves to nothing while still reading as verified
- [[connext-app-diagram-is-hand-written-per-locale]]: The Connext page (www.conduction.nl/connext) hardcodes its Workspace Apps diagram in connext.mdx per locale, so a new or renamed fleet app is missing there until someone adds it to both the EN and NL page by hand.
- [[consolidating-migrations-and-renaming-tables]]: How to squash a Nextcloud app's migrations into one and rename its tables, and which parts Doctrine reconciles for you
- [[counting-schema-collisions-was-wrong-three-times]]: Three independent ways a fleet schema-slug collision count comes out wrong, and the two measurements that actually agree
- [[development-and-beta-disagree-on-every-app-id]]: development has completed the iq rename for ALL 17 apps while beta/main still carry old ids — so neither id alone is correct and cross-app lookups need a newest-first LIST
- [[display-string-is-not-the-stored-value]]: Translating an enum label silently broke colour lookup, chrome strings, and four e2e assertions — every surface that renders a stored value must be changed together
- [[dossiq-capability-notes-are-reissued-from-the-market-intelligence-corpus]]: In dossiq openspec/parity/capabilities.json the dossiqNote of a row is regenerated from the private market-intelligence corpus on every sync, so a fix must start there; only the hand-written note field survives a sync
- [[first-sighting-is-not-where-a-value-lives]]: First sighting is not where a value lives
- [[gate-106-cross-app-schema-slug]]: Gate 106 refuses a NEW cross-app schema-slug claim, using a recorded fleet baseline because CI only checks out one repo.
- [[hydra-adrs-101-to-109-are-cited-under-old-numbers]]: Hydra ADRs 101 to 109 were renumbered on 26 Aug 2026 from doubly claimed numbers and old citations were never rewritten, so ADR-041, 049, 050, 051, 076, 081 or 084 in a gate, spec or comment may mean another ADR
- [[launchpad-mydash-deploy-mismatch]]: launchpad repo vs installed mydash copy — full deploy transform recipe (namespace OCA\\MyDash, table prefix mydash_, bundle rename + chunk-loader rewrite); partial transforms 500 the whole instance
- [[launchpad-mydash-halfrename]]: LaunchPad app is a half-renamed mydash; app id=launchpad (folder) but DB tables stay mydash_; nav route mismatch made menu open OpenBuild
- [[maintainability-refactors-broke-the-published-openregister-contract]]: Parameter-object refactors done for the maintainability score changed openregister's published ObjectServiceInterface; about 860 named-argument calls in 7 fleet apps would fail at runtime, and every green test hid it
- [[merging-nextcloud-vue-to-development-does-not-release-it]]: nextcloud-vue publishes to npm only from main/beta, so a change merged to development reaches no app until a release — and the version an app INSTALLS is set by package-lock.json, not by the package.json range, so a permissive caret proves nothing
- [[nc-app-rename-checklist]]: Renaming an installed Nextcloud app id requires DB + config.php cleanup or occ fatals at bootstrap
- [[other-apps-call-openregister-by-class-name-lookups]]: Fleet apps call openregister methods through dynamic lookups (Server::get by class string, method_exists, $obj->{$verb}, named args), so a 'no external caller' check that greps imports misses them and the break is SILENT
- [[prune-retireds-guard-failed-open-under-occ]]: openregister:schemas:prune-retired counted zero objects for schemas that held rows, and handled only one row per (app, slug)
- [[register-slugs-are-documented-as-frozen-and-integriq-renamed-its-own]]: fleet policy records OpenRegister register slugs as frozen forever, but integriq ships a repair step renaming its own slug openconnector to integriq, so a consumer pinned to the old slug reads zero rows silently
- [[rename-crossing-boundaries]]: A vocabulary rename silently breaks every boundary where a name is a CONTRACT — wire fields, stored keys, DB columns, routes, PSR-4, shorthand properties — and none of it fails static analysis
- [[renaming-a-schema-slug-has-nine-hiding-places]]: A schema-slug rename hides in nine shapes; a grep for the obvious two ships a silent 404, and the import never removes the old row.
- [[renaming-a-value-not-a-name]]: Renaming a stored VALUE (inkomend→inbound) differs from renaming a property — the same word can live in two vocabularies, and the dangerous half is the READ
- [[retiring-a-schema-has-six-places-to-follow-it]]: A decidiq schema rename or fold is only half-done at the fragment — six other places hold references, and none of them fails loudly.
- [[routable-is-not-reachable]]: A nav refactor's removals must keep each entry REACHABLE, not merely leave its route alive; and the local check:manifest validates only the BASE manifest, so the assembled one goes unchecked.
- [[shared-service-context-leaks-between-callers]]: OpenRegister's ObjectService keeps register/schema as instance state — a pending schema ref left by one caller is re-resolved inside a LATER caller's register, and the error names a schema that call never mentioned.
- [[the-app-id-channel-inventory]]: The 10+ places a Nextcloud app id is DERIVED rather than written, and the 5 syntaxes one value hid behind — sweep all of them up front instead of discovering them one CI round at a time
- [[the-denominator-is-the-thing-you-get-wrong-not-the-measurement]]: a fleet gate's false-positive rate was measured three times on repos that could not exhibit the class being claimed, and each time the discipline was right and the sample was wrong
- [[the-fleet-rename-took-cross-app-bindings-dark-everywhere]]: The iq rename moved BOTH the app id and the PHP namespace, and every consumer binding pinned to one spelling failed closed and silently across five apps
- [[the-migration-tool-neutered-its-own-map]]: A rename applier rewrote the rename map's own Dutch keys into English, leaving identity entries — the repair step then migrates nothing and reports success
- [[the-seed-required-schema-list-is-a-slug-renames-ninth-hiding-place]]: planninq's e2e never ran because ci-seed.sh still required the old slug after #575 renamed it; the seed exits before Playwright starts, so every spec reports as not run
- [[value-map-keys-go-stale-when-names-move]]: A property-anchored value map is keyed on property NAMES — a name-translation wave on development silently invalidates every key, and the tests stay green against the old base
- [[what-a-value-rename-must-never-touch]]: Five positions where a Dutch string is not vocabulary — statutory wire values, natural-language keyword lists, bilingual tolerance lists, hash seeds and regex literals
- [[x-openregister-app-is-load-bearing]]: x-openregister.app in a register descriptor is NOT metadata — with it on the new app id, decidiq's fragment seedData objects never imported and the Goals index rendered empty, twice; reverting that one line turned E2E green

<!-- MEMBERS:END -->
