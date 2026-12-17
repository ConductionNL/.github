# Constructor-Signature Changes — Cross-File Test Safety

When a PR modifies a constructor signature (adds / removes / reorders parameters, or
introduces a new dependency the constructor stores), the change ripples out to every
test file that instantiates the class. Nextcloud DI auto-wires production callers, so
the *runtime* keeps working — but tests instantiate directly with `new Foo(...)` or
`createMock()` + positional args, and PHPUnit's default mock behaviour hides the fallout
until the whole suite is red.

Promoted from 5 observations across `openregister#1357`, `openregister#1445`,
`AnnotationNotificationDispatcher` test-fix regressions, and multiple sibling PRs.

---

## Trigger patterns

Run this check whenever a PR diff shows any of:

- A `+` line inside a `public function __construct(...)` header that adds a positional
  parameter (even between existing optionals — see "high-risk signal" below).
- A `+` line inside a service method body that adds a new precondition check on an
  injected dependency (`$this->userManager->userExists($uid)`, `$this->rbac->has(...)`,
  `$this->session->getUser()`, …).
- A `+` line changing the *type* of an existing parameter (nullable → required,
  interface → concrete class, etc.).

---

## Step 1 — enumerate call sites

```bash
# For a class name Foo in the diff:
grep -rn "new Foo(" tests/ lib/ 2>/dev/null | grep -v vendor/
# Also grep for setUp() helpers that build the class:
grep -rn "make${CLASS}\|build${CLASS}\|create${CLASS}(" tests/
```

Every hit is a call site that needs verification. Nextcloud's DI (`\OCP\AppFramework\App`
+ `ContainerInterface->get()`) auto-resolves the new dependency in production, so
production files usually don't need updates. Tests do.

---

## Step 2 — verify test-side positional shape

For every `new Foo(...)` in `tests/`, confirm the argument count matches the post-PR
constructor arity. Local reproduction is faster than waiting for CI:

```bash
cd <clone>
composer test 2>&1 | grep -E "ArgumentCountError|Too few arguments"
```

`ArgumentCountError: Too few arguments to function Foo::__construct(), N passed, M expected`
is the deterministic signal. Report each broken test file as its own inline comment
anchored on the `new Foo(` line — the fix is one edit per site.

**Specific high-risk signal**: a required parameter added *between* existing optionals
(e.g. `__construct(A $a, B $b = null, C $c, D $d = null)` — the required `C` after
optional `$b`). This shape is a near-certain test breakage unless the same PR updates
every test. PHPUnit's `createMock()` fills unnamed args with `null`, and `null` for a
required non-nullable param throws `TypeError` at instantiation.

---

## Step 3 — verify test-mock stubs for new precondition dependencies

When a fix commit adds a new guard call inside a service method — shape
`$this-><dependency>-><check>(...)` — the matching `*Test.php` must stub the dependency
to return the *permissive* value. Otherwise PHPUnit's default of `false` / `null` /
empty-array silently drops every happy-path assertion.

Detection recipe:

```bash
# 1. What new dep-checks does the fix commit introduce?
git diff <base>..HEAD -- lib/ \
  | grep -E "^\+" \
  | grep -oE '\$this->\w+->\w+\(' \
  | sort -u

# 2. What's stubbed in the test's setUp()?
grep -A2 "createMock" tests/Unit/<Foo>Test.php \
  | grep -E "->method\('.*'\)->willReturn"
```

For each dep-check in output 1, output 2 must contain a matching stub. Common shapes:

| New dep-check | Required stub |
|---|---|
| `$this->userManager->userExists($uid)` | `->method('userExists')->willReturn(true)` |
| `$this->rbac->hasPermission(...)` | `->method('hasPermission')->willReturn(true)` |
| `$this->session->getUser()` | `->method('getUser')->willReturn($this->mockUser)` |
| `$this->config->getAppValue(...)` | `->method('getAppValue')->willReturn('expected-value')` |

Missing stub = every happy-path test silently fails on the next CI run. Post as 🔴
blocker (test suite will be red) with the single-line `setUp()` fix.

**Canonical observation**: `AnnotationNotificationDispatcher` F05 fix on
openregister#1357 added `$this->userManager->userExists($uid)` guards to every
recipient-extraction path. Test class mocked `IUserManager` with no `userExists` stub;
PHPUnit returned `false` for every recipient; every emit-assertion failed silently.
CI stayed red for two review rounds because phpcs gating masked PHPUnit.

---

## Step 4 — CI-gate ordering pitfall

Some CI pipelines gate PHPUnit behind phpcs / ESLint success (single job, sequential
steps). When the earlier step fails, PHPUnit shows `skipped` — not `failure`. Once the
earlier step passes on a later commit, PHPUnit *finally* runs and surfaces failures
that were latent since the constructor-signature commit landed.

Do NOT read `flipped from skipped → failure` as "this commit introduced a regression."
Diff the workflow's gating logic; PHPUnit failures are usually latent and only visible
now because the upstream gate cleared. See
[re-review-context.md §Verify author claims](re-review-context.md#verify-author-claims-against-the-head-sha)
for the head-SHA verification recipe.

---

## Guardrail summary

| When you see | Do this | Skip this at your peril |
|---|---|---|
| `+` line in `__construct(...)` signature | `grep -rn "new <ClassName>(" tests/` | Runtime green + suite red — masked by DI |
| Required param added between optionals | Post 🔴 blocker on every mismatched `new` site | `TypeError` on next CI run |
| New `$this->dep->check(...)` guard inside a service method | Grep test setUp() for matching `->willReturn(true)` stub | Happy-path silently drops; CI red masked by other gates |
| PHPUnit flipped `skipped` → `failure` between commits | Attribute failure to earlier commit + upstream gate clearing, not this commit | False-positive regression call |
