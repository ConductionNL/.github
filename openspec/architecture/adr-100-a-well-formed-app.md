# ADR-100: A well-formed app — identity, repository root, `lib/` vocabulary, and the custom-page ratchet

## Status

Proposed

## Date

2026-08-24

> **Renumbered 099 → 100 on 2026-08-25.** This ADR was authored and merged
> (hydra#616) claiming 099, which
> [ADR-099](adr-099-acting-on-behalf-of-a-user.md) had already taken in
> hydra#615, merged a few hours earlier. Two files named `adr-099-*` existed on
> `development` until this correction. Commit messages predating it — including
> `ConductionNL/stackiq#743`, which cites "ADR-099 Decision 2" — refer to *this*
> document; the Decision numbers are unchanged.
>
> The number was claimed by reading the local checkout's gaps rather than the
> integration branch, which is the same class of mistake this ADR's own Decision
> 6 guards against elsewhere: a measurement taken against the wrong ref.

## Context

A structure sweep on 2026-08-24 measured every checked-out app in the workspace
against `nextcloud-app-template`, which is the fleet's baseline by construction:
it is what a new app is cloned from. Nineteen apps were readable.
`zaakafhandelapp` could not be — see Decision 1's note. `openregister` is
measured but scored separately throughout: it is the technical core, it owns no
schema entities, and holding it to the frontend norms below would mean rewriting
36 custom pages and a 40-module store to no benefit.

Everything below is a `git ls-files` / `git grep` count over **tracked files
only**. The working tree is not the subject — the question is what the
repository carries.

**What is already uniform, and needs no rule:** `vendor/` and `node_modules/`
are correctly ignored in all nineteen repositories, zero tracked files each.
`templates/` matches the template's two entry points in eleven apps, and every
deviation is a justified extra entry point (`portal.php`, `site.php`,
`builder.php`, `settings/personal.php`) rather than drift. Neither is legislated
here.

### (1) An app's id and its directory have drifted apart in ten of nineteen

Nextcloud resolves an app by **directory name**. `appinfo/info.xml <id>` is
therefore not metadata about the app — it is a claim about where the app must
live. The 2026-08 renaming programme moved ids without moving directories:

| directory | `<id>` | github repo |
| --- | --- | --- |
| openconnector | integriq | openconnector |
| docudesk | filinq | docudesk |
| softwarecatalog | stackiq | softwarecatalog |
| larpingapp | larpinq | larpingapp |
| procest | dossiq | dossiq |
| scholiq | learniq | scholiq |
| decidesk | decidiq | decidiq |
| openbuild | buildiq | openbuild |
| doriath | keepiq | doriath |
| hrmq | humaniq | hrmq |
| app-versions | app_versions | app-versions |

Nine apps match (openregister, opencatalogi, launchpad, pipelinq, shillinq,
portaliq, hermiq, planix, and the template).

The mechanism intended to bridge the gap is a `Makefile` carrying `dev-link` /
`dev-unlink`, which symlinks `../<app-id> → <repo-dir>`. It is present in seven
apps and **the correlation is inverted**: shillinq, portaliq and hermiq have one
and do not need it (id == dir), while openconnector, docudesk, softwarecatalog,
larpingapp, doriath, hrmq and app-versions need one and do not have it. Worse,
shillinq's and portaliq's Makefiles are unedited template copies — identical
md5, still reading *"Makefile for nextcloud-app-template"*, still symlinking
`../app-template`. They are inert.

No symlink exists anywhere in the workspace: `ls -la | grep '^l'` returns
nothing, and none of `integriq filinq stackiq larpinq dossiq learniq decidiq
buildiq keepiq humaniq planninq` exists as a directory.

**Honest scope of this evidence:** this is a workspace measurement. It does not
prove these apps fail to load in the running container, which may mount paths
differently. What it does establish is that the shim intended to cover the gap
is not covering it, and that two spellings of one fact are being maintained by
hand.

**Resolved 2026-08-26 — the container mounts them under the id, and that
changes what Decision 1 is for.** The question above was answered by reading
the running stack rather than the workspace:

```
$ docker inspect nextcloud --format '{{range .HostConfig.Binds}}…'
apps-extra/openconnector   -> /var/www/html/custom_apps/integriq
apps-extra/decidesk        -> …/decidiq
apps-extra/docudesk        -> …/filinq
apps-extra/doriath         -> …/keepiq
apps-extra/hrmq            -> …/humaniq
apps-extra/openbuild       -> …/buildiq
apps-extra/planix          -> …/planninq
apps-extra/softwarecatalog -> …/stackiq
apps-extra/procest         -> …/dossiq   apps-extra/scholiq -> …/learniq
```

Every one of the ten mismatched apps is bind-mounted under its `<id>`. **They
load correctly. Nothing is broken today**, and the "the app will not load"
reading of this section was wrong.

What the fleet actually has is **three mechanisms for one fact**: the directory
name, the `dev-link` Makefile, and the docker-compose bind mount — and only the
third is load-bearing. That is why the Makefile correlation looked inverted:
it is not a shim that is failing to cover the gap, it is a **dead mechanism**
nobody depends on, which is exactly why three of them could sit unedited
naming `app-template` without anyone noticing.

Decision 1 therefore stands, but for a different reason than it was written
for. The risk is not a broken dev environment; it is that the id is carried in
docker-compose — a file outside the app repository, invisible to every gate and
to anyone reading the app alone — so an app whose `<id>` moves keeps working
locally while nothing in the app says why.

### (2) `type: "custom"` is the majority of pages in three apps

ADR-024 already calls `custom` an *"escape hatch via `customComponents`"* and
anticipates its collapse as declarative page types land. Measured against the
page-type vocabulary over `src/manifest.json` + `src/manifest.d/*.json`:

| App | pages | custom | declarative | custom % |
| --- | ---: | ---: | ---: | ---: |
| larpingapp | 82 | 1 | 81 | 1% |
| hrmq | 121 | 2 | 119 | 1% |
| shillinq | 969 | 55 | 914 | 5% |
| scholiq | 731 | 60 | 671 | 8% |
| softwarecatalog | 78 | 9 | 69 | 11% |
| opencatalogi | 47 | 6 | 41 | 12% |
| decidesk | 327 | 48 | 279 | 14% |
| openconnector | 74 | 11 | 63 | 14% |
| procest | 158 | 26 | 132 | 16% |
| pipelinq | 179 | 39 | 140 | 21% |
| launchpad | 6 | 2 | 4 | 33% |
| openbuild | 20 | 7 | 13 | 35% |
| hermiq | 46 | 26 | 20 | 56% |
| docudesk | 24 | 19 | 5 | 79% |
| doriath | 16 | 13 | 3 | 81% |
| portaliq | 45 | 0 | 45 | 0% |
| planix | 2 | 0 | 2 | 0% |
| *openregister* | *39* | *36* | *3* | *92% — scored separately* |

**A large view directory is not the signal.** scholiq carries 67 files under
`src/views/` and is at 8% custom — its manifest is doing the work. The apps
bypassing the manifest are doriath, docudesk and hermiq, and two of them have
small view directories. Counting files would have named the wrong apps.

**Dead views are not a fleet problem.** Transitive reachability — roots being
components referenced from non-`.vue` files, then following imports through the
`.vue` graph — finds zero unreachable views in twelve of eighteen apps. The only
real cluster is opencatalogi at 8 of 26.

### (3) `lib/` has grown single-class domain namespaces

A fleet-common vocabulary has emerged that is not stock Nextcloud but *is*
consistent, and is blessed rather than flagged below: `Sections/` (18 apps),
`Portal/` (11), `Lifecycle/` (10), `Mcp/` (9), `Resources/` (6),
`EventListener/` (4).

The drift is directories holding exactly one class. scholiq has thirteen —
`Analytics Bpv CourseEvaluation Engagement Payments PeerReview Plagiarism
Proctoring Progress Release Sections StudyProgress` — beside a `Service/`
holding sixty-two files. shillinq has eight. A namespace with one class in it is
a `Service/` class wearing a directory, and it makes the tree unnavigable
without buying any isolation.

Separately, Nextcloud's convention for background jobs is `lib/BackgroundJob/`.
Five apps use `lib/Cron/` instead (openconnector 16 files, hermiq 9,
opencatalogi 3, scholiq 1), and two carry **both** — openregister (11 + 43) and
app-versions (2 + 3).

### (4) The repository root is where scratch accumulates

Against the template's 38 root files:

- **softwarecatalog carries 63 extra**, roughly thirty-five of them one-off
  investigation scripts committed to the repository: `check_basic.php`,
  `check_db.php`, `debug_database_direct.php`, `find_objects_simple.php`,
  `cleanup_schema.php`, `compare_archimate.{php,py}`, eighteen `test_*.sh`, plus
  a dozen stray status markdown files.
- **openregister carries 40**, including `composer.phar` and `phpstan.phar` —
  committed binaries — plus `no-admin-idor-findings.log`.
- **opencatalogi carries 32**, ten of them stray design markdown, plus
  `phpcs-output.json`, `phpcs-output-after.json` and `coverage.txt`.
- **doriath** carries a file named `npx` and `Vault-app.docx`; **openbuild**
  carries a file literally named `"s*buildiq\""`, a shell-quoting accident.
- `composer-setup.php` is tracked in five apps.

Meanwhile ignore rules are missing: `.stale/` in **all nineteen**, `.e2e-state/`
in eighteen, `.phpunit.result.cache` in eight, `test-results/` in four.

Some near-universal additions are not scratch and should move *into* the
template rather than be flagged: `eslint-suppressions.json` (13 apps),
`CHANGELOG.md` (11), `task-audit.json` (11), `vitest.config.js` (10).

### (5) Two Proposed ADRs already own the frontend-duplication findings

The sweep also measured twenty-four bespoke `Kpi*.vue` components (scholiq 12,
procest / pipelinq / decidesk 4 each) duplicating nextcloud-vue's `CnStatWidget`
/ `CnKpiGrid` / `CnStatsBlock` / `CnGaugeWidget`, and app-local object stores
far past the template's two modules (doriath 30 files, docudesk 18, pipelinq 17,
launchpad 16).

**Both are already ADR-071's territory** — its Decision 2 deletes the app-local
`store/modules/object.js` variants in favour of `createObjectStore`, and its
Decision 6 names the KPI SFC sprawl explicitly. This ADR does not restate them.
It records one thing ADR-071 does not: **`nextcloud-app-template` itself ships
the violation.** Its `src/store/modules/object.js` is a hand-rolled
`defineStore('object')` calling raw `fetch()` with `getRequestToken` — ADR-071
Decision 1 and Decision 2 both. Every app created from the template is born
carrying it, which is why the pattern keeps reappearing after each migration.

## Decision

### 1. An app's directory name is its app id

`appinfo/info.xml <id>` and the directory Nextcloud loads the app from are one
fact. Where they differ the app is misconfigured, not merely inconsistent.

The resolution is to **rename the directory to the id**, not to maintain a shim.
Where a repository is transitionally cloned under another name, a `dev-link`
Makefile is permitted, and it MUST derive its target from `<id>` rather than
being copied. A `Makefile` in an app where id == dir is deleted.

`.gitmodules` is the authority for a submodule's URL; a local `.git/config`
override that points elsewhere is drift. Seven submodules currently carry
Codeberg URLs in `.git/config` while `.gitmodules` names GitHub — which is why
`zaakafhandelapp` could not be initialised for this sweep, alongside a
directory-permission failure. GitHub is the only host.

### 2. The repository root is a closed set

An app's root may contain the template's files plus an allowlist declared in the
app's own architecture record. Anything else is scratch and belongs in an
ignored working directory.

Unconditionally forbidden at any path: `*.phar`, `composer-setup.php`, `*.log`,
`*.result.cache`, and one-off `check_*`/`debug_*`/`find_*`/`cleanup_*` scripts.
Investigation scripts are deleted rather than relocated — git history holds them
if one is ever wanted back.

`.gitignore` MUST cover `vendor/ node_modules/ coverage/ playwright-report/
test-results/ .e2e-state/ .phpunit.cache .phpunit.result.cache .stale/`.

### 3. `lib/` has a closed namespace vocabulary and no single-class domains

Stock Nextcloud — `AppInfo Controller Service Db Migration Settings Listener
Event Command BackgroundJob Exception Repair Dashboard Notification Middleware
Provider Search Activity` — plus the six fleet directories the census found in
common use: `Sections Portal Lifecycle Mcp Resources EventListener`.

A directory under `lib/` holding exactly one class is not a namespace. It
collapses into `Service/`.

Background jobs live in `lib/BackgroundJob/`. `lib/Cron/` is not a Nextcloud
convention and is retired; an app carrying both directories has one of them by
accident.

### 4. `type: "custom"` is a budgeted escape hatch — a ratchet, not a ceiling

Extending ADR-024, which already frames `custom` as an escape hatch.

**An app's custom-page count MUST NOT increase from its committed baseline.**
There is no absolute cap and no percentage ceiling.

A new custom page requires a `_meta` justification in its manifest fragment
naming **the declarative page type that is missing**. That is the clause that
does the work: it converts each custom page from a local shortcut into a
feature request against nextcloud-vue, which is where the fix belongs.

A ceiling was considered and rejected — see Alternatives. The three apps that
would be most affected by one are the three least able to act on it this
quarter, and a gate that puts six repositories permanently red is a gate that
gets suppressed.

### 5. The template is fixed before the fleet is

No migration mandated by this ADR or by ADR-071 begins in a leaf app until
`nextcloud-app-template` no longer carries the pattern being migrated away from.
Concretely and first: the template's `src/store/modules/object.js` is replaced
with `createObjectStore` from nextcloud-vue and its raw `fetch()` with the
shared client, per ADR-071 Decisions 1 and 2.

A fleet sweep that leaves the source unfixed re-seeds the defect with every new
app, and the fleet has run that loop already.

### 6. Enforcement — one gate per decision, each a ratchet, each printing its number

Gate numbers are claimed at implementation time, not here.

- **Decision 1** — parse `<id>`, compare to the loadable directory, HARD FAIL on
  mismatch without a shim; FAIL on a `Makefile` whose target name ≠ `<id>`; FAIL
  on a `Makefile` where id == dir.
- **Decision 2** — diff root tracked files against the template. HARD FAIL on
  the unconditional list; WARN on undeclared additions until each app has
  declared its allowlist, then promote to blocking.
- **Decision 3** — enumerate `lib/*`. FAIL on an unknown namespace, on any
  directory with exactly one PHP file, and on `lib/Cron/`.
- **Decision 4** — count custom vs declared pages on the **effective** manifest
  (fragments merged, per ADR-037), compare to a committed baseline, FAIL on
  increase. Diff-scoped per ADR-020.
- **Every gate emits its count on every run, passing or failing.** A gate that
  prints nothing when it passes cannot be shown to have run — the failure mode
  this fleet keeps rediscovering.

**The census in Context is committed as the ratchet floor before any gate
lands**, re-measured against each app's integration branch rather than whatever
was checked out.

### 7. openregister is scored separately

Exempt from Decision 4 and from the store norms of ADR-071. It is the technical
core, owns no schema entities, and its custom pages are the platform surfaces
the declarative types are themselves built on.

It is **not** exempt from Decisions 1, 2 or 3. A committed `composer.phar` is a
defect in the core exactly as it is in a leaf.

## Consequences

**Positive:**

- The two spellings of an app's identity collapse to one, and the class of
  failure where an app silently does not load — and every `occ` command and
  `isInstalled()` probe moves with it — becomes mechanically visible.
- Decision 4's justification clause routes pressure to nextcloud-vue instead of
  into app-local components, which is the only direction that reduces total
  work.
- Decision 5 stops the re-seeding loop. Without it, each migration is followed
  by new apps carrying the same defect.

**Negative / trade-offs:**

- **Decision 1 is the largest single mechanical change in the fleet.** Renaming
  ten directories touches `.gitmodules`, local scripts, container mounts and
  every developer's muscle memory. It is also the only fix that removes the
  ambiguity rather than managing it.
- **Decision 4 lets doriath and docudesk stay as they are indefinitely.** A
  ratchet with no ceiling freezes an 81% app at 81%. That is deliberate — the
  alternative puts six repositories red on day one — but it means the worst
  cases need a per-app plan the gate will never force.
- **Decision 2's allowlist is unwritten.** Until each app declares one, the
  undeclared-additions check is a warning, and a warning nobody clears is a
  warning nobody reads.
- **Decision 3 will be argued.** `Grading` (4 files) and `Timetabling` (5) in
  scholiq are not single-class and survive the rule as written, yet they are the
  same shape as the thirteen that do not. The rule is mechanical because a
  judgement-based one cannot be gated; it therefore under-catches.

## Alternatives considered

- **A 15% ceiling on custom pages** — rejected. It puts doriath, docudesk,
  hermiq, openbuild, launchpad and pipelinq red immediately. ADR-097 Decision 8
  reached the same conclusion for the same reason: a gate that blocks everything
  is a gate that gets suppressed.
- **A cap on absolute custom-page count** — rejected. It would name scholiq (60)
  and pipelinq (39) as the worst offenders when both are proportionally healthy,
  and let doriath at 13-of-16 through. It measures app size, not discipline.
- **Counting `src/views/` files** — rejected. It names scholiq, procest and
  pipelinq, none of which is bypassing the manifest, and misses doriath and
  docudesk, which are.
- **Five separate ADRs (099–103)** — rejected. Two of the five restated ADR-071
  Decisions 2 and 6 and one restated ADR-024. Overlapping ADRs make a gate's
  citation ambiguous and the originals look settled when they are still
  Proposed.
- **Maintaining the symlink shim rather than renaming** — rejected. It is the
  status quo, and the status quo produced three inert Makefiles and seven apps
  that need one and lack it. A shim that must be maintained by hand in every
  repository is not a mechanism.
- **Gates first, codify what sticks** — rejected as the primary route, but
  partially adopted: Decision 2's undeclared-additions check and Decision 4 both
  ship as warnings before promoting.

## Related

- **ADR-024** — the app manifest; defines the page-type vocabulary and already
  frames `custom` as an escape hatch. Decision 4 extends it.
- **ADR-071** — the shared frontend runtime; owns `createObjectStore`, `cnFetch`
  and the KPI-sprawl finding. Decision 5 is this ADR's only addition to it.
- **ADR-026** — the three sanctioned store-migration patterns the Decision 5
  work follows.
- **ADR-037 / ADR-044** — the `manifest.d` fragment pipeline; Decision 4 counts
  the effective manifest it produces.
- **ADR-020** — diff-scoping, which Decision 6's ratchets inherit.
- **ADR-097** — the navigation budget; the ratchet-not-ceiling model in
  Decision 4 and the emit-the-count rule in Decision 6 are both taken from it.
- **ADR-096** — the dashboard/index/detail norm, which is what most of the
  `custom` pages in Decision 4 should be collapsing into.
