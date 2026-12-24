# conduction/hydra-gates

The mechanical quality gates, packaged so **any** repo can run them against
its own diff — without hydra, without hydra's containers, and without
credentials.

> **How many gates are there?** Ask the runner, not a README — and read the
> COVERAGE line, not the banner:
>
> ```
> [hydra-gates] ALL 61 GATES GREEN
> [hydra-gates] COVERAGE: 58 of 61 declared gates reported a result.
> [hydra-gates] GATES THAT DID NOT RUN: 4 24 33
> ```
>
> That is a real run (openbuild#113, 2026-08-04, pinned `v1.0.1`). Three
> defensible numbers for one sentence: **61** declared at that pin, **63**
> declared on `main`, **58** actually executed. The figure a reader needs is
> per-run — it moves with the consumer's pinned ref, their diff and their
> toolchain — so no static count can be right for everyone.
>
> This line used to carry one anyway. A count in prose has nothing to
> reconcile against; the runtime coverage block does. Consumers and other
> repos should write "the Hydra mechanical quality gates" and link here.
> `hydra-gates-require-full-coverage` is ON by default: a gate whose subject
> matter exists but did not report is an error. Gates that are legitimately not
> applicable do not fail it.

This directory is the **single source of truth** for the gate runner
(`scripts/run-hydra-gates.sh`), its ~25 Python/JS helpers (`scripts/lib/`), its
vendored schemas (`scripts/schemas/`) and the distributable entry point
(`bin/hydra-gates`). `ConductionNL/hydra` no longer carries a copy — it
delegates here (see [Why it lives in `.github`](#why-it-lives-in-github)).

### The vendored manifest schema, and who keeps it current

`scripts/schemas/app-manifest-v2.schema.json` is a **copy** of the schema
`@conduction/nextcloud-vue` publishes. Gates 22 and 53 judge every app's
manifest against this copy on purpose: the fleet's pinned library generations
differ, and pinned-first would mean "valid against whatever the app happened to
install".

A copy with no keeper drifts. Measured 2026-09-19 it was four minor versions
behind (2.33.0 against a published 2.37.0), and the two instruments gave
opposite verdicts on the same file: dossiq's `npm run check:manifest` passed
with zero errors while gates 22 and 53 rejected `savedViewPlaces`, a key the
library had published. No app could fix that, because the schema is not in any
app's repo (#785).

`.github/workflows/hydra-gates-schema-sync.yml` now watches the registry every
day and opens a pull request when the copy falls behind, closing any older sync
pull request it supersedes. Weekly was not enough: on 2026-10-21 the copy was at
2.96.0 against a published 2.138.0, with two sync pull requests sitting open,
and dossiq, portaliq and shillinq failed gates 22 and 53 on keys the library
already accepted.

Drift is also named where it bites. When the app running the gate has a newer
`@conduction/nextcloud-vue` installed than the vendored copy, gates 22 and 53
append `VENDORED SCHEMA BEHIND: …` to their failure reason. To check by hand,
`node scripts/lib/vendored_schema_freshness.js` compares the copy with npm
latest (`--strict` exits 1 when behind). It opens a pull
request rather than pushing, because CI resolves these gates at `@main`: a
bump reaches all 21 swept apps the minute it lands. The pull request carries
the output of `scripts/lib/diff_schema_strictness.js`, which names every
constraint that got **stricter**. `none` means the bump can only turn red into
green. Anything else means it can redden a manifest that passes today, and the
fleet's effective manifests need validating against both schemas first.

---

## Adopting it in a repo

### Option A — the shared CI workflow (no composer needed)

If your repo already calls the shared quality workflow, set one input:

```yaml
jobs:
  quality:
    uses: ConductionNL/.github/.github/workflows/quality.yml@main
    with:
      app-name: yourapp
      enable-hydra-gates: true
```

The `hydra-gates` job checks this repository out, resolves the PR's real base
branch, and runs the gates. It works for any repo — PHP or not.

**It is opt-in and defaults to `false`.** A hard gate switched on for the whole
fleet at once would turn many repos red simultaneously; each repo enables it
when its own diffs are clean.

### Option B — `composer require-dev` (gates inside `check:strict`)

Three edits to `composer.json`, then one `composer update`.

**1. Point composer at this repository.** It is **public**, so this needs no
credentials in any repo or CI runner. `"no-api": true` makes composer clone over
git rather than the GitHub API, so a rate-limited unauthenticated runner cannot
turn into a failed install:

```json
"repositories": [
    {
        "type": "vcs",
        "url": "https://github.com/ConductionNL/.github.git",
        "no-api": true
    }
]
```

**2. Require it:**

```json
"require-dev": {
    "conduction/hydra-gates": "^1.0"
}
```

**3. Add the scripts, and put `gates` in `check:strict`:**

```json
"gates":      "hydra-gates --app-dir .",
"gates:full": "hydra-gates --app-dir . --full"
```

Then `composer update conduction/hydra-gates`.

`vendor/conduction/hydra-gates` lands at about 1.2 MB. The org profile, the
website and the docs tree are `export-ignore`d and do not follow.

### Retiring your vendored `check-l10n.js`

Gate 117 runs the shared `scripts/check-l10n.js`, which reads PHP `t()` calls and
`lib/Settings` schema JSON as sources of a MISSING translation, not only of an
unused one. Every per-app copy could only ever read `src/`. See
[MIGRATION-check-l10n.md](MIGRATION-check-l10n.md) for how an app moves across
and what to do with the findings it inherits.

The gate follows the run's scope. A full run reads the whole tree. Under
`--scope-to-diff` only strings a changed file produces can be MISSING (a
changed `l10n/en.json` or `nl.json` widens that to the whole tree), and UNUSED
keys are judged only when `l10n/en.json` changed. The checker takes the list as
`--changed-files=<file>`, one path per line.

### Upgrading to `v1.1.0` from `v1.0.x`

`^1.0` picks this up on the next `composer update`, and **verdicts move**. Three
things to do before you upgrade:

1. **Make `ajv` resolvable before the gates run** — `npm ci`, or
   `npm --prefix <package-dir> install --no-save ajv` (Option A's shared
   workflow already does this). Gate 22 previously fell back to a structural
   lint that checks only the AppHost blocks and reported the result as a PASS;
   it now **fails** with a named reason rather than certifying a manifest it
   never schema-validated. Gate 53 has always refused to run without it.
2. **Expect gate-22 verdicts to move in both directions.** Its verdict used to
   come from the app's own `npm run check:manifest`; it now comes from the
   vendored canonical validator, and the app script is surfaced as an advisory.
   Apps whose local checker was weaker will surface real findings; apps failed
   by a stale app-local page-type enum will go green.
3. **Treat `: SKIPPED` and `: NOT APPLICABLE` as "did not run", not as a pass**,
   if you parse `^\[gate-N\]` lines. Two verdicts, and they differ: `SKIPPED
   (structural|wiring)` is a coverage GAP, `NOT APPLICABLE` means the gate had
   no subject matter here. Neither is a result. See *Reading a green* below.

The upside: **gate 53 becomes usable under `--scope-to-diff`**. It was
previously unenablable on any repo with manifest debt, because a one-line change
reproduced the full-repo finding count exactly.

### Gates 12–22, audited by planting a defect in each (`.github#271`)

Every gate in this band was given one textbook true positive in a real fleet
repo and asked to catch it. Four could not, and their PASS lines meant nothing:

| Gate | What it was doing instead |
|---|---|
| **20** or-objectservice-api | **Had never fired, anywhere.** Its search pattern began with `->`, which `grep` parses as options (`invalid option -- '>'`, exit 2); `2>/dev/null \|\| true` discarded both the message and the status. Now uses `grep -- …`, and the receiver (`$…objectService->`) is part of the pattern rather than "the file mentions ObjectService", which alone would have produced 14 false findings on openregister. |
| **17** redundant-controller | Four of the six names in its ObjectService CRUD list do not exist on ObjectService — they are what gate-20 flags as fabricated — and `return new JSONResponse($this->objectService->findAll(…))` was discarded as "response wrapping" before the call inside it was ever looked at. The commonest pass-through shape was invisible. |
| **14** route-reachability | The ten routes `AppHost\Routes::standard()` supplies are not literals in a leaf's `appinfo/routes.php`, so invariant 2 never judged them. Deleting `SettingsController::update()` from an adopter left `PUT /api/settings` resolving to nothing — a ReflectionException 500, not a 404 — and the gate reported PASS (`#265`, closed). |
| **15, 16, 18** | `2>/dev/null \|\| true` + `wc -l`: a checker that crashed wrote nothing, so the count was 0, so the gate said PASS. With `python3` replaced by a stub that always exits 1, gates 12 and 17 said `SKIPPED (wiring)` and 15/16/18 said `PASS`. They now require the checker's terminal `# count=` marker. |

Also: **gate-22's verdict no longer depends on where the gates were checked
out.** `ajv` was resolved relative to this package, so an app with
`node_modules/ajv` installed in its own root still got
`SCHEMA VALIDATION DID NOT HAPPEN` when the package sat outside its tree —
and the message asserted "no node_modules", which was false. Resolution is now
anchored on the manifest's own repo root, then cwd, then this package, and the
degradation names every directory it searched.

Verdicts move: gate-20 and gate-17 can now produce findings in repos that were
green. Gates 15/16/18 can now report `SKIPPED (wiring)`, which is a coverage
gap, not a pass — see *Reading a green*.

---

## The shipped OpenRegister contracts are opt-in, not autoloaded

`hydra-gates/contracts/` ships OpenRegister's published contract, so a leaf app
can typehint it under PHPUnit without the OpenRegister app installed:

| File | Kind | What it is |
|---|---|---|
| `ObjectServiceInterface.php` | interface | the data-access surface |
| `ObjectEntityInterface.php` | interface | the object a read returns |
| `RegisterSlugResolverInterface.php` | interface | finds the slug a register answers to on this instance |
| `RegisterSlugResolution.php` | **final class** | the value `resolve()` returns |
| `EmailLinkReaderInterface.php` | interface | reads the Nextcloud Mail messages linked to an object |
| `ObjectFileReaderInterface.php` | interface | reads the files attached to an object |
| `FileTextReaderInterface.php` | interface | reads the text of one Nextcloud file, storing nothing |
| `IdentifierMatchInterface.php` | interface | finds the rows of a semantic kind that carry an identifying number (BSN, KvK, phone) |
| `ReplyThreadResolutionInterface.php` | interface | resolves which object a mail reply belongs to, under a granted run identity |
| `ObjectTaskReaderInterface.php` | interface | reads the tasks on one object |
| `ObjectTaskRecord.php` | class | one task on an object, as `ObjectTaskReaderInterface` returns it |
| `ToolInvocationRecorderInterface.php` | interface | records an invocation of an app's own MCP tool beside OpenRegister's own |
| `SearchOptions.php` | class | the object selection and views of a search, as `searchObjects()` takes them |
| `ObjectSelection.php` | class | the id set and the objects one object uses that a search is restricted to |
| `RegisterSchemaSlugs.php` | class | the register slug and schema slug a slug search names |
| `ObjectSaveOptions.php` | class | where and how `saveObject()` stores an object |
| `BulkSaveOptions.php` | class | where and how `saveObjects()` stores a batch |
| `ObjectFindOptions.php` | class | register, schema, extend, files, render and audit of a read |
| `ObjectDeletion.php` | class | the object `deleteObject()` removes, and how |
| `ObjectPatch.php` | class | the partial data `patchObject()` merges |
| `LockRequest.php` | class | the lock `lockObject()` takes |
| `UnlockRequest.php` | class | the lock `unlockObject()` releases |
| `ObjectValidationVerdict.php` | class | the answer of `validateObject()` |
| `ObjectFindTarget.php` | class | the register and schema scope the values above carry |
| `SaveActor.php` | class | who a save acts as |
| `SavePolicy.php` | class | events, validation and insert-only choices of a save |
| `BulkBatchDefaults.php` | class | the batch defaults of a bulk save |
| `LockRunStep.php` | class | the flow run step that takes a lock |
| `AccessScope.php` | enum | which access checks a scoped object call applies (Caller, SkipRbac, SkipTenancy, System) |
| `ObjectScopingInterface.php` | interface | `withScope(AccessScope)`, the flag-free replacement for `_rbac` / `_multitenancy` |
| `ScopedObjectServiceInterface.php` | interface | the object calls `withScope()` returns, bound to one scope |

Each file is a byte-for-byte copy of the same file in openregister's
`lib/Contract/`. No namespace rewrite, no header, no index. Gate 67 fails the
build when the two directories differ in any byte, or when a file is in one and
not the other.

**Adding a file to openregister's `lib/Contract/` takes a release here too.**
Copy it into `contracts/` unmodified and cut a hydra-gates release. Then bump
openregister's `composer.lock` to that release. Gate 67 prefers the consumer's
own `vendor/` copy over the one beside the runner. CI never runs `composer
install` for the gates, so CI goes green as soon as this repo ships the file. A
local checkout with an older release in `vendor/` keeps reporting it as "NOT
shipped" until the lock moves. `RegisterSlugResolution` and `RegisterSlugResolverInterface`
landed in openregister#3571, here in #739, and first shipped in v1.18.0. `EmailLinkReaderInterface`
first shipped in v1.19.0, so an openregister lock on v1.18.0 still fails gate 67 locally.

The thirteen value classes (`ObjectSaveOptions` to `LockRunStep` above) are the
values `ObjectServiceInterface` names in its signatures, published by
openregister's task 7.2 so the contract is self-contained. openregister keeps
their old names, `OCA\OpenRegister\Kernel\Contracts\Value\<Name>`, as
deprecated subclasses, so values built under the old name are still accepted.
A test double that `implements ObjectServiceInterface` (or extends
openregister's `ObjectService`) must type those parameters with the published
name or wider; one typed with only the old Kernel name is narrower and fatals at
class load. Typing it `ObjectSaveOptions|PublishedObjectSaveOptions` (old name
or published name) loads against both the old and the new contract, because PHP
matches a union member by name without loading the other class.
`ObjectFileReaderInterface.php` was in openregister's `lib/Contract/` but not
here, which kept gate 67 red until it shipped.

`ObjectServiceInterface::searchObjects()` and `countSearchObjects()` now take
one `SearchOptions $options` (ids, uses and views) in place of the three
trailing `?array $ids`, `?string $uses` and `?array $views` parameters. A test
double that implements the interface must take the new signature once its lock
moves to the release that carries it. `FileTextReaderInterface`,
`IdentifierMatchInterface`, `ReplyThreadResolutionInterface`,
`ObjectTaskReaderInterface`, `ObjectTaskRecord`,
`ToolInvocationRecorderInterface`, `SearchOptions`, `ObjectSelection` and
`RegisterSchemaSlugs` were in openregister's `lib/Contract/` and not here, and
three files had drifted, which kept gate 67 red until this copy caught up.

They are **not** autoloaded. This package used to declare

```json
"autoload": { "psr-4": { "OCA\\OpenRegister\\Contract\\": "hydra-gates/contracts/" } }
```

and that was a bug, not a convenience. The prefix is *longer* than
openregister's own `OCA\OpenRegister\` → `lib/`, PSR-4 is longest-prefix-wins,
and the package installs into every consumer's `vendor/` — so whichever app's
autoloader registered first defined OpenRegister's contract **for the whole
process**. Measured on a real instance: softwarecatalog's vendored copy was
supplying openregister's own interface, and a v1.8.0 copy without
`patchObject()` broke callers of the real one (ConductionNL/.github#531).

A consumer that needs these contracts requires them from its own test
bootstrap, behind a guard:

```php
foreach (['ObjectEntityInterface', 'ObjectServiceInterface', 'RegisterSlugResolution', 'RegisterSlugResolverInterface', 'EmailLinkReaderInterface', 'ObjectFileReaderInterface', 'FileTextReaderInterface', 'ObjectFindTarget', 'SaveActor', 'SavePolicy', 'BulkBatchDefaults', 'LockRunStep', 'ObjectSaveOptions', 'BulkSaveOptions', 'LockRequest', 'UnlockRequest', 'ObjectFindOptions', 'ObjectDeletion', 'ObjectPatch', 'ObjectValidationVerdict', 'IdentifierMatchInterface', 'ReplyThreadResolutionInterface', 'ObjectTaskReaderInterface', 'ObjectTaskRecord', 'ToolInvocationRecorderInterface', 'SearchOptions', 'ObjectSelection', 'RegisterSchemaSlugs', 'AccessScope', 'ScopedObjectServiceInterface', 'ObjectScopingInterface'] as $contract) {
	$fqcn = '\\OCA\\OpenRegister\\Contract\\' . $contract;
	if (interface_exists($fqcn) === false && class_exists($fqcn) === false) {
		$shipped = __DIR__ . '/../vendor/conduction/hydra-gates/hydra-gates/contracts/' . $contract . '.php';
		if (file_exists($shipped) === true) {
			require_once $shipped;
		}
	}
}
```

**Keep the `class_exists()` half.** `RegisterSlugResolution` is a class, and
`interface_exists()` is always false for a class. With that check alone, the
guard requires the shipped copy even when OpenRegister already loaded the real
one. PHP then fatals with `Cannot declare class
OCA\OpenRegister\Contract\RegisterSlugResolution, because the name is already
in use`. That only happens where OpenRegister is installed, so a unit run
without it stays green and hides the bug.

Put it **before** anything that implements the interface — a stub entity that
`implements \OCA\OpenRegister\Contract\ObjectEntityInterface` fatals inside the
bootstrap otherwise, which is a dead run rather than a failed test. And put it
in the bootstrap `phpunit.xml` actually loads: several apps ship two or three.

`interface_exists()` rather than a fallback autoloader, because
`spl_autoload_register` appends relative to *registration order*, and
registration order across independently loaded apps is exactly the thing nobody
controls. Asking whether the contract is resolvable is order-independent.

### The bootstrap is not enough if your `lib/` typehints the contract

**Psalm and PHPStan never run the test bootstrap.** They resolve types through
the composer autoload map, so the guarded `require` above is invisible to them.
If the interface appears in *production* code — a constructor promotion, a
parameter type, a `::class` fetch in `lib/` — the analyser will now report it as
undefined, and the count is not small: 204 errors on decidiq, 213 on stackiq,
all the same class.

That is analysis-only. The class still exists at runtime, because OpenRegister
supplies it. So the fix is a stub, not an autoload entry — putting it back into
the autoloader is precisely the defect this change removed.

**Psalm** — in `psalm.xml`:

```xml
<stubs>
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectServiceInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectEntityInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/RegisterSlugResolverInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/RegisterSlugResolution.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/EmailLinkReaderInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectFileReaderInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/FileTextReaderInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectFindTarget.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/SaveActor.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/SavePolicy.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/BulkBatchDefaults.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/LockRunStep.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/AccessScope.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ScopedObjectServiceInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectScopingInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectSaveOptions.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/BulkSaveOptions.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/LockRequest.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/UnlockRequest.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectFindOptions.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectDeletion.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectPatch.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectValidationVerdict.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/IdentifierMatchInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ReplyThreadResolutionInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectTaskReaderInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectTaskRecord.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ToolInvocationRecorderInterface.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/SearchOptions.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/ObjectSelection.php" />
    <file name="vendor/conduction/hydra-gates/hydra-gates/contracts/RegisterSchemaSlugs.php" />
</stubs>
```

**PHPStan** — in the app's own `phpstan.neon`:

```neon
parameters:
    scanDirectories:
        - %currentWorkingDirectory%/vendor/conduction/hydra-gates/hydra-gates/contracts
```

Not in the shared base: openregister owns the real `lib/Contract/`, and scanning
the vendored copy there would declare the same class twice.

This was missed when the prefix was removed, because the migration was verified
against PHPUnit in both directions and the analysers were never run. Two apps
went red on adoption. Check `lib/`, not just `tests/`.

---

## `stubs/` is a different thing from `contracts/`

`hydra-gates/stubs/` holds files that are **never loaded at all**. Not by an
autoloader, not by a test bootstrap. They exist so psalm and phpstan can resolve
a sibling Nextcloud app's classes, and nothing else reads them.

That is why they are not in `contracts/`. The contract files above are
`require`d for real by a leaf app's PHPUnit bootstrap, and the section above
tells apps to point phpstan's `scanDirectories` at the whole `contracts/`
directory. A file that must never be loaded does not belong in a directory apps
are told to load wholesale. An app that already carries its own stub for the
same class would get a duplicate declaration out of it.

Wire a stub file by name, from the app's own config:

```xml
<stubs>
    <file name="vendor/conduction/hydra-gates/hydra-gates/stubs/openregister-apphost-bootstrap.stub.php" />
</stubs>
```

```neon
parameters:
    scanFiles:
        - vendor/conduction/hydra-gates/hydra-gates/stubs/openregister-apphost-bootstrap.stub.php
```

### `openregister-apphost-bootstrap.stub.php`

`OCA\OpenRegister\AppHost\Bootstrap`, the AppHost composition root (ADR-040).

A leaf that composes its own registrars rather than calling
`Bootstrap::register()` still has to bind the store controller the shared route
table declares. Every such leaf writes the same guarded call:

```php
if (class_exists(Bootstrap::class) === true) {
    Bootstrap::aliasStoreController(context: $context, ...);
}
```

`openregister` is a sibling app, not a composer dependency, so psalm cannot
resolve the class. It decides the guarded block is dead and reports `UnusedParam:
Param context is never referenced in this method` about a parameter passed on the
very next line. decidiq and filinq were both red on `development` for this, and
planninq had already paid for a hand-vendored copy. Suppressing the finding would
also suppress the next genuinely unused parameter in the same method.

Gate-14 reads the same call, for its own reason. `StoreController` is absent
from the leaf BY DESIGN (ADR-114 Decision 4 — the leaf declares a store, the
engine serves it), so `store#search` and `store#install` name a class that is
not on disk and route-reachability reported them as `controller-class-not-found`
while they resolved fine at runtime. A file that names `AppHost\Bootstrap` AND
makes the static call `Bootstrap::aliasStoreController(`, both in non-comment
code, now counts as adoption of the STORE PLANE — and of nothing else: it
exempts the `store` slug only, never the five generics `Bootstrap::register()`
aliases, because the engine keeps them as separate calls. Prose does not count,
and neither does an import beside a same-named method of the app's own. The
fixtures in `test-fixtures/route-registration/store-plane{,-absent,-coincidental}/`
hold it to all three: `store-plane/` still reports an unwired `settings#index`,
the `-absent` sibling differs only by the call living in a docblock, and the
`-coincidental` one imports Bootstrap but calls `$this->aliasStoreController()`
— in both of those, both store routes must still be reported.

OpenRegister is its own store-plane adopter (its Marketplace page reads the
plane like a leaf), and it makes the call from `lib/AppHost/AppHostRegistrar.php`
inside `namespace OCA\OpenRegister\AppHost;`, where the unqualified
`Bootstrap::aliasStoreController(` already is the engine's class and no import
names it. That spelling counts too, under two conditions: the file's namespace
is exactly the engine's AppHost namespace, and no `use` in it binds a different
class to the short name `Bootstrap`. `store-plane-engine/` is exempt (its
unwired `gadget#run` is still reported); `store-plane-engine-shadowed/` adds
`use OCA\Fixture\Legacy\Bootstrap;` and must report all three store routes.

**The stub carries the engine's public surface only, and it can drift.** When
`openregister/lib/AppHost/Bootstrap.php` changes a public signature, change this
file with it. A stub that disagrees with the engine is worse than no stub,
because it makes a wrong call look checked.

---

## What it needs at runtime

`bash`, `git`, `python3` (about twenty gates are Python helpers) and `node`
(gates 22 and 53 only). PHP is required only because composer is one of the two
delivery mechanisms; **no gate executes PHP**.

**Gates 22 and 53 need `ajv` resolvable, and both now say so instead of
degrading quietly.** `ajv` is already a transitive devDependency in every fleet
app's `package-lock.json`, so a `npm ci` resolves it; a bare checkout without
`node_modules` does not. Gate 53 has always refused to run without it. Gate 22
used to fall back to a structural lint that checks only the AppHost blocks and
report the result as a PASS — a manifest certified without ever being
schema-validated. It now fails with a named reason instead. Set `NODE_PATH` or
run `npm ci` before the gates if you see it.

**No gate needs a Nextcloud runtime.** Nothing under `scripts/` loads
`../../lib/base.php` — that constraint belongs to `phpunit`, not to the gates,
so a repo can gate itself without an instance.

Anything missing is named on stderr along with what it left uncovered. There is
no `|| echo '...skipping'` anywhere in this package: a missing prerequisite is a
loud, visible, stated skip, and a gate that could not run is **never** counted
toward a green.

---

## The exit code

**The exit code is the number of failing gates.** It is not collapsed to 0/1,
because flows route on the count.

| Code | Meaning |
| --- | --- |
| `0` | every gate that ran passed |
| `1`..`n` | that many gates failed |
| `98` | passed, but coverage was incomplete — only with `--require-full-coverage` |
| `99` | **the gates could not run at all** — unresolvable base ref, missing runner, not a git repo |

`99` sits deliberately outside the gate-count range so a configuration error can
never be misread as 99 failing gates.

A caller that wraps this in a 0/1 contract (`composer check:strict`) must
capture and report the gate exit code separately, so a `99` stays visibly
distinct from a gate failure. Nothing was gated is not the same as nothing was
wrong.

---

## Scope: full by default (ADR-020 is superseded)

**The gates scan the ENTIRE tracked tree by default. Diff scoping is opt-in.**

ADR-020 scoped every gate to the PR's diff so inherited debt could never block a
PR. That is reversed, deliberately — see
[ADR-020-SUPERSEDED.md](ADR-020-SUPERSEDED.md) for the decision, the reasoning,
and what it costs (the first `development → beta` run after it lands surfaces
the fleet backlog at once; the last wide-scope measurement was ~3,900 findings).

The scope is **two independent, named inputs**, and both are printed every run:

| input | controls | default | how to set it |
|---|---|---|---|
| **file scope** | which files the **state** gates open | `full` | `--scope-to-diff` / `--diff`, or `HYDRA_GATE_SCOPE=full\|diff` |
| **delta base** | what the five **delta** gates compare against | resolved whenever possible | `--base REF` / `$HYDRA_GATE_BASE_REF` / auto-detect / `github.event.before` |

Every run emits exactly one machine-readable `[hydra-gates] SCOPE-MODE: full|diff`
line. **Read that, never the prose** — inferring the scope from whether a base was
printed, or from a gate's own wording, has been wrong at least once each.

Gates **16, 29, 47, 48 and 61** ask what a *change* did and cannot be answered by a
checkout. With a base they run at any file scope; with none they report
`NOT APPLICABLE` **by name, with a reason** — never `PASS`, and never counted as one.

**Gate 19 (e2e-coverage) is delta-scoped whenever a base exists** too, since
2026-09-12: it counts only the scenarios in spec files the change added or
modified, at either file scope, and sweeps the whole repository only on a run
with no base at all (the audit mode). Until then the base reached it only under
`--scope-to-diff`, so every full-scope pull-request run printed the repository's
entire backlog: 1,342 advisory lines on dossiq, none about the change. With a
base the gate also knows which scenario headings the change **added**, and for
those an `@e2e exclude` does not count — they are reported on their own lines as
`new scenario without a test` and counted separately on the summary line. A
scenario written today is written with its test; an exclusion is for a scenario
that predates the suite. Existing scenarios keep their exclusion semantics.
Since hydra#711 (2026-09-28) the gate also reads the scenarios of **open
changes**: a touched `openspec/changes/<change>/specs/<cap>/spec.md` is in scope,
and so is every delta spec of an open change the diff touches any file in, so
an implementation PR that ticks the change's `tasks.md` is checked against the
change's scenarios. A delta scenario's ref is `<cap>::<slug>`, the ref it keeps
after archive. A scenario a `MODIFIED` block restates from the main spec is not
new, `REMOVED` and `RENAMED` blocks owe no test, and `openspec/changes/archive/`
is skipped. Before this, both kinds of PR came back `EMPTY SCOPE`.
Since 2026-12-06 the gate also names every **anchorless citation**, an
`@e2e openspec/specs/<x>/spec.md` directive with no `#<scenario>`, as a
`[gate-19] WARN <file>:<line>` line. Such a citation names a file, credits no
scenario, and used to be skipped in silence. The warning is advisory and never
counts towards the verdict: dossiq carried 14 of them when it landed, 13 on
purpose.

A delta gate also has to decide what *counts* as a change, and a plain `git diff`
answers "a line moved". gate-16 therefore compares each changed file against its
own base version with layout normalised away on both sides: brace style (K&R vs
Allman), indentation and intra-line spacing, a trailing comma, two spellings of
one string, and a statement re-wrapped across lines. Adopting
`nextcloud/coding-standard` consequently reports nothing, while a changed value,
a new parameter or an edited string still reports (`.github#395` — measured
1071 → 0 findings across the fleet's seven adoption PRs, with a positive control
per rule). The narrowing intersects git's own answer, so it can only ever shrink
the scope. `git diff -w` does **not** express this: a brace is a token that moved
lines, not whitespace that changed width.

`.github#435` extended the same normalisation to **JS / TS / Vue**, for
`@nextcloud/prettier-config`, and added the one rule prettier makes unavoidable:
it re-prints parentheses from its own precedence table, in both directions
(`return (…)` appears, `(a && b) ? c : d` loses its pair). A parenthesis is
dropped only when the expression inside binds **strictly tighter** than both
neighbours, so associativity never enters the argument and `(a || b) && c` keeps
its pair. Four JS-specific hazards are **refused** rather than reasoned about,
each with its own control: an array **elision** (`[a, , b]` is three elements),
an **ASI**-sensitive line break (`return` + `x` is not `return x`), a re-wrap
across a **`//`** (which uncomments what followed, or comments out what follows),
and a line break inside a **template literal** (a character of the string).
Measured on the fleet's prettier PRs: pipelinq#820 **468 → 11**, shillinq#545
**197 → 1**, scholiq#329 **125 → 2**, openregister#2466 **29 → 1**, with
`development` at PASS throughout and the PHP path byte-identical over 3,054 real
file pairs.

To get the old behaviour explicitly:

```bash
hydra-gates --scope-to-diff --base origin/development
HYDRA_GATE_SCOPE=diff hydra-gates
```

### The base ref

A base that resolves to nothing produces a report of zero failures that is
indistinguishable from a clean one. So:

- The base is resolved from a stated precedence chain and **printed** every run:
  `--base` → `$HYDRA_GATE_BASE_REF` → `origin/HEAD` → `origin/development` →
  `origin/main` → `origin/master`.
- **On a diff-scoped run, an unresolvable base stops the run with exit 99.** It is
  never treated as an empty diff, and no green is printed. **At full scope it is
  NOT fatal** — it costs the five delta gates and nothing else, so refusing would
  discard 59 real verdicts to punish one bad input. The five say so by name.
- **A base you named explicitly is never silently replaced.** Substituting a
  different one would scope the run to something you did not ask for and would
  not read about.
- **There is no `HEAD~1` fallback.** On a squash-merged mainline `HEAD~1` is the
  previous release, so it would silently scope a PR against the wrong tree.
- **`@{upstream}` is deliberately excluded, and must never be added back.** The
  tracking branch of a feature branch is that same branch on the remote, so
  diffing against it compares the branch to itself and returns an empty set the
  moment the branch is pushed — which is exactly when CI runs. This was not
  theoretical: the first end-to-end run of this package reported **58 gates
  green over 0 changed files**.
- A genuinely empty diff is **stated as empty** rather than reported as a pass.

### When the base IS HEAD: pushes to a mainline branch

A base that resolves to the **same commit as HEAD** is a valid ref, so nothing
in the chain above rejects it — and it makes the diff empty by construction.
This is not a rare misconfiguration. It is what **every push to `development`
or `main` looks like**: `origin/development` and `HEAD` are the same commit.

Two readings of that have shipped, and both were useless:

| version | behaviour on a mainline push | why it is worthless |
|---|---|---|
| ≤ v1.4.0 | empty diff → every gate iterates nothing → **PASS** | permanently green. Measured on shillinq `c64e9fe`: 52 gates green in 22 s; the same commit unscoped fails 18 |
| v1.5.0 | **exit 99**, refuse to pass over nothing | correct about the evidence, and it fires on every mainline push in every repo — permanently red |

A permanently-green gate and a permanently-red gate carry the same amount of
information about the code, and both train readers to stop looking.

From **v1.5.1** the base is not missing on a push — it is simply not the
branch's own name. GitHub supplies the pusher's previous tip as
`github.event.before`, so the honest scope for a push is `before...HEAD`:
what this push actually changed. For a squash-merge that is exactly the
squashed commit's diff; for a merge commit it is everything the merge brought
in.

This engages **only** when the resolved base is already HEAD — i.e. only where
the alternative is a refusal. A push to a feature branch, where
`origin/development` is genuinely behind HEAD, is scoped exactly as before and
ignores the event entirely. Every pull-request run is untouched.

Where the push's previous tip genuinely cannot be used, the run still exits 99,
and the reason is named:

| case | decision |
|---|---|
| `before` is the null SHA (this push **created** the branch) | **99.** There is no previous state; the only available scope is the whole tree, which is the audit mode and would report inherited debt as if this push wrote it |
| `before` == HEAD (a push that moved the ref nowhere) | **99.** Still a self-comparison, whatever supplied it |
| `before` is unreachable (**force-push** abandoned it) | one targeted `git fetch origin <sha>`, then `--unshallow` if the checkout is shallow; if it still cannot be fetched, **99** |
| shallow checkout (`fetch-depth: 1`) | recovered by that same fetch — this is the common, fixable cause |
| no shared history (force-push onto an unrelated tree) | **99** |

`$HYDRA_GATE_PUSH_BEFORE` overrides the event payload. It exists so the
invariant suite can drive each row above without a runner, and so a human can
reproduce a CI run locally with the scope CI used.

**Outside a push, a base that IS HEAD is refused, not rewritten.** The runner
used to fall back from a self-comparison to the empty tree (#183: audit
everything rather than nothing) whether or not a push context existed. Measured
2026-09-12 on a dossiq clone: `--scope-to-diff --base fake-base`, where
`fake-base` had been created at HEAD and the two-line change under test was
uncommitted, put 4,753 files in scope and took 22m48s, and gate-16 then reported
161 methods in files the change never touched. Every gate had honoured the base
it was given; the base had been rewritten to "everything" in the preamble. The
fallback is now reserved for a push whose previous tip is unusable
(`GITHUB_EVENT_NAME=push`, or `$HYDRA_GATE_PUSH_BEFORE` set). With no push
context the run exits 99, names the uncommitted files if there are any (the
runner diffs committed history; an uncommitted edit is in no diff it can
compute), and names `--full` as the way to ask for the audit.
`scripts/lib/test_gate_local_base_is_honoured.sh` holds all three properties: a
plain local branch name scopes every gate to the one committed change (gate-16
names only the changed file, the run finishes in seconds), a base at HEAD is
refused with zero `[gate-` lines, and the push fallback still fires on a push.

### gate-33 in a separate CI job: `--axe-external`

gate-33 (axe-core) is the one gate whose input comes from a browser, and the
shared quality workflow judges it in its own `Hydra Gates (axe)` job since
2026-09-12, so the other gates no longer wait ~30 minutes behind Playwright.
That job runs `scripts/lib/check_axe_report.py`, the same helper the runner's
gate-33 calls when the report is in the tree. The main gates job passes
`--axe-external` when the caller set `enable-axe`; gate-33 then reports
`NOT APPLICABLE` *to that run* by name, pointing at the job that owns the
verdict, and stays out of the coverage tally. Without the flag, `--axe-enabled`
with no report is still a structural gap, which is right for a single job and
wrong for a split.

### Per-gate timing

Every run ends with a `[hydra-gates] TIMING:` block: the total, then one
`[hydra-gates] TIMING gate-N <name>: <seconds>s` line per gate, slowest first. The number is the wall clock between consecutive verdict
lines, which is exact for this runner because each gate's body sits between the
previous verdict and its own; the clock starts at gate 1, so the shared set-up
(scope resolution, the mask probes) is charged to nothing.

Under `--scope-to-diff` a gate that takes longer than the budget
(`HYDRA_GATE_TIMING_BUDGET`, default 5 seconds) gets an advisory
`[hydra-gates] TIMING WARNING:` line naming it. It is prefixed `[hydra-gates]`
and not `[gate-N]` on purpose: it is not a verdict, it does not count in the
COVERAGE tally, and it never fails a run. Its job is to make the next gate that
reads the whole tree on a diff-scoped run show up as a number, rather than as a
run that felt slow.

### Scope granularity, and where file granularity is not enough

Most gates scope by **file**: a finding in a file the PR did not touch does not
block. Gates 51 (schema-property-titles) and 55 (detail-page-discipline) go
finer and scope by the **changed lines** inside a touched file, so legacy debt
elsewhere in a file you edited does not block either.

Gate 53 (effective-manifest-crossref) used to scope by file, and for that gate
file granularity was indistinguishable from no scoping at all: an app's entire
navigation surface lives in `src/manifest.json` + `src/manifest.d/*`, so
touching any of it re-judged all of it. Measured 2026-08-03 on a one-line
`title` change:

| repo | full-repo | diff-scoped (before) | diff-scoped (after) |
| --- | --- | --- | --- |
| pipelinq | 24 | 24 | 0 blocking, 24 reported PRE-EXISTING |
| shillinq | 246 | 246 | 0 blocking, 397 reported PRE-EXISTING |

Gate 53 now separates two things that are not the same:

- **Answering** a cross-reference needs the whole assembled manifest. You cannot
  resolve `menu[].route` → page id, or check the ADR-044 no-orphan-removal
  invariant, from a diff. That part of the gate is legitimately whole-repo and
  stays so.
- **Blocking** on the answer does not. Every finding carries a JSON pointer that
  resolves to a page id, a menu id or a top-level block, and it blocks only when
  the PR touched that entry.

Findings on untouched entries are **printed as `PRE-EXISTING`, never dropped**,
and their count is reported on stdout, so a scoped green cannot be read as "the
manifest is clean". Findings that address the manifest as a whole (no entry to
attribute them to), and any PR whose scope cannot be determined — a brand-new
fragment untracked at base, a changed register JSON, a parse failure — block
regardless. Unverifiable scope is never treated as narrow scope.

The only part of the suite that is whole-repo **by nature** — as opposed to by
oversight — is that residual set of gate-53 invariants. Everything else measured
on 2026-08-03 (gates 34, 51, 55) narrows correctly, and the two other
whole-manifest checks in the same family, gates 22 and 52, are triggered only
by a change to the artefact they judge.

---

## Reading a green

A green from this package says how much it covers, because a green that
overstates its coverage is the same defect as `|| echo '...skipping'` one layer
up.

Every gate in the runner is wrapped in a prerequisite test (`if [ -d src ]`,
`if [ -f tests/axe/report.json ]`, …). Until 2026-08-03 a gate whose
prerequisite was absent emitted **nothing at all** — no line, no count, no
trace — and the runner still closed with `ALL 63 GATES GREEN`. Measured across
13 fleet repos, **gate 33 (axe-core) had never run in any of them**: the
`tests/axe/report.json` it consumes is produced by a `scripts/run-browser-tests.sh`
that exists in no app, while `axe-core` sits in every app's `devDependencies`
so the prerequisite looks wired. Every green the fleet had ever produced
excluded accessibility runtime checking, and nothing said so. Gate 24
(integration-parity) was absent in most repos for the same structural reason.

Both layers now account for it. A gate that cannot run says so on its own line:

```
[gate-24] integration-parity: SKIPPED — no scripts/check-integration-parity.sh …
[gate-33] axe-core: SKIPPED — no tests/axe/report.json in this repo — axe-core
          never ran against a rendered DOM, so contrast / landmark /
          ARIA-validity / live-region accessibility is UNVERIFIED. …
```

Since 2026-08-04 gate 33's report can actually be produced. The shared quality
workflow (`ConductionNL/.github/.github/workflows/quality.yml`) takes an opt-in
`enable-axe` input that runs `@axe-core/playwright` against the app's routes
inside the Playwright job — the only job with both a booted Nextcloud and a
browser — and hands `tests/axe/report.json` to the gates job as an artifact.
Set `enable-axe: true` (plus `axe-routes` for a settings-only app, which has no
root route) and gate 33 stops reporting SKIPPED.

It is off by default for the same reason `enable-hydra-gates` is: measured
against a **vanilla** Nextcloud 34 with no Conduction app installed at all,
core's own `/apps/files/` and `/settings/user` already carry three
serious/critical violations, so the first run in a repo will be red and part of
that red is not the app's to fix.

The runner that produces the report refuses to write one it has not earned — it
self-tests against a deliberate `button-name` violation on every run, rejects a
route that answered HTTP ≥ 400, and the gates job re-validates the downloaded
file before gate 33 reads it. All of that exists because gate 33 reports **PASS**
on a `tests/axe/report.json` containing exactly `{}`: a report written by a
crashed step would convert this gate's loud skip into a silent false pass, which
is worse than where it started.

and every run — `bin/hydra-gates` **and** a direct `run-hydra-gates.sh`
invocation — ends with the accounting:

```
[hydra-gates] COVERAGE: 60 of 63 declared gates reported a result (2 not applicable
[hydra-gates]           to this repo/diff; 60 of 61 applicable gates ran).
[hydra-gates] NOT APPLICABLE — subject matter absent from this repo or this diff.
[hydra-gates] These do NOT count against coverage. Each stated its own reason above:
[hydra-gates]   gate-4 composer-audit
[hydra-gates]   gate-33 axe-core
[hydra-gates] GATES THAT DID NOT RUN — they inspected NOTHING, and their subject
[hydra-gates] matter is UNVERIFIED by this run:
[hydra-gates]   gate-24 integration-parity
[hydra-gates] 60 GATE(S) GREEN — but 1 of 61 APPLICABLE gates DID NOT RUN (named above).
```

### Three states, not two

Neither a `SKIPPED` nor a `NOT APPLICABLE` line counts as coverage — a gate
reporting that it did nothing did nothing. But only two of the three fail:

| verdict | meaning | counts against coverage? |
|---|---|---|
| `NOT APPLICABLE` | the gate's subject matter does not exist in this repo, or (on an opt-in diff-scoped run) in this diff — no `src/` at all, no composer file in the change set; **or the gate is a DELTA gate and this run has no base** | **no** |
| `SKIPPED (structural)` | the subject matter EXISTS and nothing produced the gate's input — e.g. a repo that registers integration leaves but ships no parity check | yes |
| `SKIPPED (wiring)` | the gate's own machinery is missing — a helper script, a tool not on PATH | yes |

`--require-full-coverage` (ON by default in the shared workflow) turns the last
two into exit 98. It ignores the first — that is what makes it switchable-on at
all: before the split, a Tier-0 app with nothing wrong with it failed on 30 of
63 gates, 25 of them merely because they are wrapped in `if [ -d src ]`.

Two properties stop `NOT APPLICABLE` becoming a mute:

- **Silence still counts against coverage.** A gate that emits nothing at all is
  a gap by default. To stop counting it must *declare* itself not-applicable, by
  name and with a reason.
- **The category is validated.** `na`, `structural` and `wiring` are the only
  accepted values; anything else is a hard gate failure, never a default. A gate
  cannot stop counting by misspelling its reason.

`--axe-enabled` (set by the shared workflow from `enable-axe`) tells the runner
whether the caller undertook to produce gate-33's report. Without it a missing
report means "this repo has not opted into runtime a11y enforcement" — a visible
choice in the caller's workflow, not a hidden gap. With it, a missing report
means the producer broke, and that fails.

The inventory is read out of the runner itself rather than hardcoded, so adding
gate 64 does not silently leave the coverage check measuring against a stale 63.

### Waivers

Gates 16, 19 and 26 honour reason-bearing `@spec exclude`, `@e2e exclude` and
`@visual exclude` tags. That is a better mechanism than a baseline file, because
the justification lives at the point of use — but it shares the failure mode of
`decidesk/phpmd.baseline.xml`, which suppresses nothing while reading as
protection. So every run states how many waivers it honoured:

```
[hydra-gates] WAIVERS: 1 file(s) carry an '@spec exclude <reason>' tag.
[hydra-gates] WAIVERS: 92 file(s) carry an '@e2e exclude <reason>' tag.
```

A green earned by passing is then distinguishable from one earned by waiving.

### Declaring an admin-only endpoint (gate 5)

`@auth admin-only <reason>` is a **declaration**, not a waiver, and it exists
because gate 5 was otherwise unsatisfiable for a whole class of correct code.

In Nextcloud, **admin is the default and is expressed by the ABSENCE of an
attribute**: `#[NoAdminRequired]` *widens* access, so an admin-only controller
method has no attribute available to declare itself with. Gate 5's finding is
precisely "no attribute", so before 2026-08-08 such a method could only be
reported — or silently exempted by the bug in
[#196](https://github.com/ConductionNL/.github/issues/196), where a docblock
*mentioning* `#[NoAdminRequired]` satisfied the grep. Two methods with
identical auth posture got opposite verdicts depending on their prose.

Closing that false negative without adding a declaration would have converted a
silent false negative into a **permanent** false positive on correct code — the
no-honest-end-state shape. So the posture is stated instead:

```php
/**
 * @auth admin-only writes billing state for every tenant; admin posture is the absence of NoAdminRequired
 */
public function update(string $id): JSONResponse
```

The reason must be at least 20 characters and sit at docblock-tag position.
**Making mere absence sufficient was considered and rejected**: absence is the
only thing gate 5 reports, so accepting it would empty the gate completely.
gate 9 (semantic-auth) still owns whether the declared posture matches the
method body.

---

## Dependency and modularity analysis (tools, not gates)

Next to gate 122's scorer (`scripts/lib/check_sig_maintainability.py`) the
package ships four tools that measure how a Nextcloud app's PHP backend hangs
together. They import the scorer from the same directory and reuse its own
dependency graph, line count, `structure()` and `rating_estimate()`. No gate
runs them and they never fail a build. Every number they print is an estimate
on the scorer's 0.5 to 5.5 scale, not an official rating.

A Nextcloud app sorts its classes by kind: controllers in `lib/Controller/`,
mappers in `lib/Db/`. So a directory under `lib/` is a layer, not a component.
These tools measure the backend both ways: per directory, and per functional
area, as declared in the app's `sigrid.components.yaml` (a `components:` block
of include patterns).

| Tool | What it measures |
|---|---|
| `analyse_dependencies.py` | Hidden code, communication lines and violation degree for the directory view and the functional view; layering (references going down, level or up between entry points, services, persistence and shared types); cycles (Tarjan) and the largest cyclic set; per area the exposed code and the pairs that reference each other both ways |
| `rate_component_views.py` | The estimated modularity rating under five component definitions: A the backend as one component, B every directory under `lib/`, C the functional areas, D as C with a foundation merged in, E as D without the foundation's references to other areas (a simulation). Also the exposed code by kind of file and by area, and per rating the largest exposed share and violation degree that still earn it |
| `deptrac_areas.py` | A deptrac config with one layer per functional area, in which every area may use the shared area and nothing else |
| `deptrac_summary.py` | A deptrac JSON report counted per layer pair: occurrences and distinct class pairs |

```
L=vendor/conduction/hydra-gates/hydra-gates/scripts/lib   # or hydra-gates/scripts/lib in this repo

python3 $L/analyse_dependencies.py . --out /tmp/deps        # add --rev REV to measure an older commit
python3 $L/check_sig_maintainability.py report . --json /tmp/base.json
python3 $L/rate_component_views.py . --report /tmp/base.json --json /tmp/views.json
#   --foundation NAME and --merge NAME[,NAME] pick the merge of view D (default Kernel and Core)
python3 $L/deptrac_areas.py . --out deptrac-areas.yaml      # --check exits 1 when the file is stale
bash $L/deptrac.sh . layers                                 # the generic layering rules
bash $L/deptrac.sh . deptrac-areas.yaml                     # the functional areas
```

The app root is the first argument. The components file defaults to
`<app>/sigrid.components.yaml`; `--components FILE` points elsewhere. An app
without one still gets the directory view, the layering, the cycles, and views
A and B. The functional view and views C, D and E are skipped, and the output
says so.

deptrac is not a dependency of this package. An app that wants the second
reading installs it with
[bamarni/composer-bin-plugin](https://github.com/bamarni/composer-bin-plugin)
in `vendor-bin/deptrac/composer.json`:

```json
{ "require-dev": { "deptrac/deptrac": "^4.7" } }
```

and runs `composer --working-dir=vendor-bin/deptrac install`. `deptrac.sh`
looks for `<app>/vendor-bin/deptrac/vendor/bin/deptrac`; `DEPTRAC=/path`
overrides it. `scripts/lib/deptrac/layers.yaml` encodes the same layer rule as
`analyse_dependencies.py`, and a test keeps the two in step.

---

## Testing the package

```
bash hydra-gates/tests/test-hydra-gates-bin.sh     # or: composer test:package

# manifest gate helpers (gate 22's verdict contract, gate 53's diff scoping).
# Install ajv first or the schema paths state a SKIP instead of passing:
npm install --no-save ajv ajv-formats
bash hydra-gates/scripts/lib/test_check_manifest.sh
node hydra-gates/scripts/lib/test_manifest_scope_filter.js
python3 hydra-gates/scripts/lib/test_manifest_diff_scope.py
```

Asserts the invariants — exit-code-is-count, loud unresolvable base, stated
empty diff, self-describing coverage, named unrun gates, one-line-per-verdict —
against a synthesized fixture repo. The positive control runs in **both**
directions: the injected violation must be *named* by the gate that catches it,
and the same fixture must go green once it is removed. A one-directional control
cannot distinguish "the check caught it" from "the check never ran".

`test_check_manifest.sh` was itself an example of that failure until
2026-08-03: it pointed at a `scripts/test-fixtures/manifest-validation/`
directory that had never existed, and `check_manifest.js <missing-path>` prints
"Tier 0, skipping" and exits 0 — which is exactly what two of its three
assertions expected. It had been green its whole life while validating nothing.
The fixtures now ship, and the suite refuses to run at all if they go missing
again.

CI for this package lives in
[`.github/workflows/hydra-gates-package.yml`](../.github/workflows/hydra-gates-package.yml):
it runs the suite, and installs the package from this repository's VCS URL into
a scratch project in a **clean `php:8.3-cli` container** — proving the published
location is installable without credentials, rather than proving a local path
works.

---

## Why it lives in `.github`

The gates need to be **public** to be distributable: `ConductionNL/hydra` is
private, so a `vcs` repository pointed at it would need credentials in every
consuming repo and every CI runner. `ConductionNL/.github` is public, and it
already owns the shared workflows every repo calls — so the same move that
solves distribution also puts the gates into the default checks.

**hydra delegates; it does not keep a copy.** `hydra/scripts/run-hydra-gates.sh`
is now a resolver that locates this package and `exec`s it, and fails closed
(exit 99, no green) when it cannot. Two copies that drift is precisely the
failure mode these gates exist to catch.

The git history was **not** imported. A subtree split would have published the
private orchestrator's commit history into a public repository. The provenance
is recorded here instead: this code was developed in `ConductionNL/hydra` and
packaged in [hydra#504](https://github.com/ConductionNL/hydra/pull/504).
