---
name: an-exemptions-reason-is-a-testable-claim
description: "Every waiver/allowlist reason names a condition — test that condition. 8 selectors excused 'for older Nextcloud releases' were dead on the OLDEST supported server, and CI had been running there all along."
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-10T18:01:18.706Z
  hub: hub_gates-detection-logic
  visibility: public
---

Measured 2026-08-10 on nldesign (PR #260), on two disposable instances —
NC 32.0.12 and NC 34.0.2, both with the `lasuite` token set active.

## The shape

`selector-liveness.spec.ts` had two lists for selectors that match nothing:

- **`SINCE`** — "markup only a NEWER server renders." Self-expiring: an
  assertion refuses to defer anything once the survey reaches `max-version`.
- **`ALLOWED`** — "kept for OLDER servers." **Nothing checked it, ever.**

Eight selectors sat in `ALLOWED` reading *"retained as fallbacks for older
Nextcloud releases"* — `.header-appname`, `.header-left a`, `.header-right a`,
`.header-right button`, `.menutoggle`, `.unified-search__button`,
`.header-start .icon-vue`, `.unified-search__input`.

`info.xml` declares `min-version="32"`, and **CI pins `stable32`**. So the
survey had ALWAYS run on the oldest server the app can run on. All eight count
**0 on 32 and 0 on 34** — dead across the entire supported range.

🔑🔥 **The data refuting the excuse was in hand on every single run. Nothing
ever compared the two numbers.** The oldest supported server IS the positive
control for "kept for older servers"; the newest is already the control for
"only newer servers render this". One half was wired, the mirror was not.

**Generalise:** a waiver's reason is a *claim about the world*. "Only on newer
X" · "only when app Y is installed" · "only while the dialog is open" · "flaky
on CI" — each names a condition that can be evaluated. If nothing evaluates it,
the waiver is permanent by accident. Prefer deriving the check from the **reason
TEXT** over a hand-set flag: a flag someone must remember to set stops working
the first time they forget, and these entries get written by whoever is in a
hurry to make the suite green.

⚠️ Also corrected there: an allowance whose reason MISDESCRIBED its own selector
(`nav.app-menu` excused as "NC34 renders the app menu differently" while
counting **1 on NC34**). **An allowance that misdescribes what it allows cannot
be audited.**

## Two of my own errors in the same session

1. **A sub-agent's note said "the La Suite header treatment does not reach NC 32
   at all"** and I nearly acted on it. Walking every rule against a live 32.0.12:
   **67 header selectors, 43 live, 24 dead.** The white bar, masked logo,
   inverted app icons and the brand-650 active app all work on 32. 🔑 **Twelve
   dead selectors was a count of what had been LOOKED AT, not a measure of the
   treatment.** The real gap was ONE control (unified search).

2. **`getComputedStyle()` read in the SAME evaluate() call that appended the
   `<style>` returned the PRE-change value** — I briefly concluded a working rule
   had failed. Style recalculation had not flushed. **Read computed style in a
   later call than the mutation.** Same family as
   [[api-green-is-not-ui-green]].

⚠️ A `docker cp` of CSS does NOT change Nextcloud's `?v=` cache-buster (derived
from app version + instance id), so the browser keeps the old sheet. Fetch the
file with a unique query and swap it in, or nothing you measure is your edit.

Related: [[dead-gates]], [[controls-that-pass-for-the-wrong-reason]],
[[ncvue-vue3-lineage-and-new-component-gates]].

## 🔑🔥🔥🔥 2026-08-11 — WHICH exemption reasons rot: the taxonomy

doriath's non-coverage **0 is real** (confirmed by a fresh full-scope run, 57 of
57 applicable gates, **zero wiring-skips**) — but it rests on far more waivers
than briefed: **83 `@spec exclude`** in gate-16 scope with only **31 distinct
reason strings** (3 reasons carry **68 of 83**), and **157 `@e2e exclude`** in
canonical specs (144 distinct).

Three sampled reasons were verified **false**:
1. 6× *"covered by the OR AppHost Newman contract collection"* — that collection
   lives in **openregister**; doriath's CI never runs it, and doriath's own two
   collections contain **zero** hits for `api/health` or `api/metrics`.
2. *"presence is captured in `user-settings::user-opens-settings`"* —
   `CompromiseRecoveryForm` is behind a click that test never performs; it
   appears **nowhere** in `tests/e2e/`.
3. 6× *"folder-name uniqueness has no dedicated spec requirement yet"* — true of
   *uniqueness*, but used to waive `create`/`rename`/`move`, each of which has a
   specified scenario under `### Requirement: Folder Management`.

🔑🔥 **The taxonomy — reasons that name a TEST ARTIFACT mostly hold; reasons that
name a STATE OF THE WORLD rot silently.** *"covered by spec X"* / *"tested in
suite Y"* can be grepped and usually survives. *"unbuilt in v0.1"*, *"verified
via occ in CI"*, *"for older Nextcloud"*, *"no requirement yet"* are claims about
a world that **moves**, and nothing re-checks them.
🔑 A waiver whose reason names another repo's test suite is the worst case: it
reads specific and verifiable, and **nothing in this repo's CI can ever execute
it.**
🔑 **3 reason strings covering 68 waivers** means one bad reason silently
multiplies. Count DISTINCT reasons, not waivers.

## 🔥🔥🔥 A test that asserted the INVERSE of its own name — and vetoed two fixes

larpingapp gate-54. The test blocking two previous `$ref` fixes asserted
`input[placeholder*="player" i]`. But `CnFormDialog` sets `placeholder` **only on
its text/number branches** — the `NcSelect` branch that renders a `$ref` gets
none. So that locator could only ever match the **plain text box**.

🔑🔥 **It was green precisely while `ocName` was NOT a selector** — i.e. it
enforced the opposite of what its name claimed, and every attempt to fix the real
defect turned it red. **Two correct fixes were reverted because of it.**

⚠️ The proposed upstream nc-vue fix ("key relations by property, not schema
slug") would have been a **NO-OP** — nc-vue already keys everything by
`field.key`. A wrong diagnosis nearly sent a change to the shared library.

⚠️ Same session, scholiq: pre-existing PR **#313** carried a correct register fix
**plus** repointing 7 `@spec` tags into a change directory — at CI scope that
takes gate-46 **0 → 8**, reintroducing exactly what a just-merged PR repaired.
🔑 **Check open sibling PRs for a fix that also carries a regression.**

### 🔑🔥🔥 How the inverted assertion slid in with NO RED WINDOW

larpingapp, git-archaeology of the `placeholder` locator:
- `987c9ee3` wrote the assertion while `ocName` had **no `$ref`** (so it was a
  plain text box, and the locator matched honestly);
- `f33fc0b8` added **`ownerRef`** with a matching description;
- `f434f76d` gave `ocName` its `$ref` → it became an `NcSelect` and **lost its
  placeholder** — but the suite stayed green **because `ownerRef` had arrived two
  days earlier and inherited the match.**

🔑🔥 **There was never a moment when the suite was red**, so no reviewer, bisect
or CI run could have caught it. The assertion silently changed which element it
described. **A locator that matches "some element" rather than THE element under
test survives the change it was written to detect.**
🔑 Proof it now measures the right thing: `✓ character create dialog exposes a
player (ocName) selector` — **171 passed / 0 failed**, versus the previous arms'
1 failed / 170 passed. **The test RAN; it did not vanish into a skip.**

⚠️ Also filed nextcloud-vue#628: `fieldsFromSchema()` **never sets
`allowCreate`**, so `CnFormDialog`'s inline-create branch is **dead for every
schema-derived field** — `ocName`'s own description advertises it, and it has
never worked.

## 🔥🔥🔥 MEASURED: 7 of 15 waivers FALSE in ONE doriath spec — and my earlier rule was too generous

`openspec/specs/secret-audit-trail/spec.md`, every cited test read line by line:
**8 TRUE / 7 FALSE.** Three systemic causes:

**1. STALE "state of the world" — the excuse EXPIRED.** Two waivers said the
producing events were *"not yet built (secret-export-gdpr unimplemented)"*.
`SecretExportedEvent`, `GdprExportPerformedEvent` and `AccountDataDeletedEvent`
**all exist and are dispatched** now. The `class_exists()` guard they leaned on
**always passes today**, so it is no longer a reason to skip anything — and the
listener mapping they point at (`AuditListener.php:113-119`) **has no test at
all.**

**2. ⚠️ CORRECTION TO MY OWN RULE — "names a test artifact" is NOT enough.** I
told agents that reasons naming a test artifact hold up. **Two here name a real
file that contains ZERO matching content**: a waiver cited `LinkShareServiceTest`
for an audit assertion — that file has **no occurrence of audit/dispatch/
AuditEvent** across all 21 methods, because the dispatch lives in
`LinkShareAuditTrail` (**which no test file references at all**). Same shape for
a retention floor enforced in `AdminSettingsService` — **a class with no test
file whatsoever**.
🔑🔥 **The check is three-part: does the named artifact EXIST · does it CONTAIN
the assertion · does it RUN in THIS repo's pipeline.** Any one of the three
fails ⇒ the waiver is false. (The third caught six waivers pointing at a real
Newman collection that lives in **openregister**.)

**3. 🔑🔥 A waiver citing a GATE THAT STRUCTURALLY CANNOT CHECK THE CLAIM.** One
asserted "no mutation surface exists", covered by gate-5 + gate-14. Read line by
line: **gate-5 never looks at the HTTP verb** (it only checks an auth attribute
is present — and would still PASS a downgrade to `#[NoAdminRequired]`), and
gate-14 only flags unrouted methods. **Neither can detect the ADDITION of a
PUT/DELETE route.** The underlying fact is currently true — three GETs — but
**nothing named enforces it.**

⚠️ Also found: two waivers TRUE on the load-bearing claim but with an unsupported
"covered by gates" clause, and two TRUE-but-half — e.g. "other users' history
preserved" asserts only the SCRUB half, with **no `expects($this->never())
->method('delete')`** and no count-before/after.
🔑 **A two-part THEN needs two assertions.** Half a claim asserted reads as a
whole claim covered.

## 🔴🔥🔥🔥 doriath waiver audit TOTAL: 19 FALSE of 42 (45%) — the "zero" does not survive reading

Three specs audited line by line against the tree at `df8666d8b`:
| spec | TRUE | FALSE |
|---|---:|---:|
| secret-audit-trail | 8 | 7 |
| secret-store-api | 15 | 1 |
| **emergency-access** | **0** | **11** |

**All 11 emergency-access waivers end with the same sentence:** *"the worktree is
not deployed and deploying to the shared dev instance is prohibited."*
🔑🔥 **That reason never applied to the path that matters.** The Playwright job
**provisions its OWN NC32 instance** (`enable-playwright: true`,
`playwright-seed-command: … ci-seed.sh`) — the shared-instance prohibition is
irrelevant to it. And the feature is fully shipped meanwhile: `EmergencyAccessView.vue`
(343 lines), routed at `/emergency-access`, in the nav, **already instrumented
with `data-testid`** for exactly these flows, with `unlockVault()` /
`gotoVaultRoute()` helpers already used by 10 other specs. `grep -ril emergency
tests/e2e/` → **0 hits**.

🔑🔥 **A waiver reason is a COMPOUND claim — one stale clause sinks it.** These
were probably true the day they were written. Nothing re-checks them, and the
feature shipped underneath.
🔑 Three of the eleven ([84]/[86]/[88]) have PHPUnit coverage that genuinely
matches the scenario and **would become honest waivers if the deployment
sentence were replaced with the real reason** (server-state/timer-driven flow).
**Fixing a false waiver can mean rewriting its reason, not deleting it.**

⚠️ Recurring sub-shape: **a two-part THEN with one part asserted.** [81] omits
"record the access level and wait period" (zero occurrences of
`getAccessLevel(`/`getWaitPeriodDays(`); [89] asserts the delete but not "pending
request cancelled" nor "cannot break glass until re-designated" — **the
scenario's own title has no test**; [87] covers the `requested` arm but never
`declined`.

🔑🔥 **Verdict: doriath's non-coverage ZERO is real at gate level and NOT real as
a statement about what is tested.** Both facts must be reported together.

## 🔥🔥🔥 DATED PROOF of the rot — and two more waiver shapes (doriath, 4th spec)

`dashboard` + `menu-architecture`: **3 TRUE / 6 FALSE.** Running total across four
specs: **25 FALSE of 51 audited (49%).**

**The rot has a timestamp.** All nine waivers were written **2026-05-27**
(`5d8bbe041`). The `/api/dashboard/summary` route landed **06-11** (`b5c918f64`),
the pending-app seeder **06-12** (`b950aa322`), the audit-log table **06-14**
(`4a92f582a`). 🔑🔥 **Six of nine rotted within two and a half weeks of being
written, and nothing re-checked them.** Waivers saying *"not wired to a live
API"* now sit next to four KPI tiles bound to that exact endpoint.

**NEW SHAPE 1 — the CIRCULAR waiver.** `dashboard` "CA action required" defers to
`admin-settings` "CA expiring soon" — **which is itself `@e2e exclude`d**
("cannot manipulate certificate timestamps… covered by PHPUnit"). 🔑🔥 **Two
waivers point at each other and no test exists at either end.** Always follow a
referral to its terminus.
✅ Contrast: the neighbouring "CA healthy" referral is *valid* — the referred
scenario carries no exclude and a real e2e reaches it. ⚠️ But its assertion is
wrapped `if (caHealthy)`, so it **silently no-ops** when the API is unhealthy.

**NEW SHAPE 2 — the reason names a verification that DOES NOT EXIST.**
`menu-architecture` "main.js delegates manifest assembly" claims gate coverage.
Read the gate package: the only gates that open `src/main.js` are icon-vocabulary
(checks `registerIcons` only) and spec-coverage (**which EXEMPTS `src/main.js`**).
**Gate-53 vendors its own PORT of `buildManifest` and never inspects the app's
assembly code.** The claim is true; nothing checks it.

⚠️ Two waivers ([22], [24]) are **stale on their stated reason while the exclusion
may still be defensible on unwritten grounds** — flagged, not smoothed over.
🔑 "Wrong reason, right outcome" still needs the reason rewritten.
⚠️ Side finding: `AuditService::recentlyAccessed()` — docblock says *"dashboard
widget source"* — has **ZERO callers and no route.**

## 🔴🔥🔥🔥 RUNNING TOTAL: 37 FALSE of 70 doriath waivers audited (53%)

Fifth batch: **12 of 19 FALSE.**

**ALL SIX blanket spec-level *"no X UI is built in v0.1"* claims are DEAD** —
secret-requests, link-sharing, secrets CRUD, key-generator, user-sharing,
application-mgmt. Every surface is built, routed via `src/manifest.json` → 
`src/registry.js`, and reachable.
🔑🔥 **Two of them are already driven by Playwright tests in the SAME REPO** —
`folder-sharing.spec.ts:221` shares via public link, and
`secret-crud-encryption.spec.ts:249` is a full CRUD round-trip. **A waiver saying
"this UI does not exist" next to a passing test that drives it is the strongest
refutation available**, and nothing looked.
🔑 **A blanket spec-level waiver is the highest-leverage thing to audit**: one
stale sentence silences every scenario beneath it.

**NEW SHAPE — "covered by the change's e2e task": points at work never done.**
Two waivers defer to a change's Playwright task. `grep` for permission
grades → **0 hits**; for ephemeral send / burn → **0 hits**. The UI is fully
built and routed in both cases; the promised tests were never written.
🔑 **A promise inside a change document is not coverage.** Follow it to a file.

**SHARPEST — the waiver contradicted by the repo's OWN seed script.** It claims
`occ` verifies a register import by repair step. But `tests/e2e/ci-seed.sh:111-113`
documents that `InitializeSettings` imports with **`force: false`, the
version-guarded path, "which can advance the recorded configuration version
WITHOUT applying anything"** — so the script **bypasses the repair step entirely**
and imports over HTTP instead. And `occ app:enable` failure is "only a
`::warning::`". **Nothing in CI verifies the claim; the workaround is checked in
next to it.**

✅ Precision worth copying: several TRUE verdicts still flagged a **wrong
artifact name** — one cites a `src/store/modules/totp.js` that **does not
exist** (real coverage is a component test), another names a health-engine spec
with **zero `totp` hits** (real coverage is a store test). **Right conclusion,
wrong citation — reword rather than trust.**

## 🔴🔥🔥🔥 FINAL RUNNING TOTAL: 48 FALSE of 85 doriath waivers audited (56%)

Sixth batch (admin-settings + user-settings): **4 TRUE / 11 FALSE.**

**NEW SHAPE — the waiver's premise about WHERE enforcement lives is fictional.**
Three waivers cite `SettingsControllerTest` because *"password rejection is
validated server-side"*. **There is no master-password validator in `lib/` at
all** — `PasswordPolicyService` only *publishes* the floors; enforcement is
**client-side** in `PasswordStrengthMeter.vue`, and the real coverage is a vitest
component spec. 🔑🔥 **The claim is covered — just not where the waiver says, and
not by the layer it names.** A waiver can be wrong about the architecture, not
just the test.

⚠️ **A boundary case the auditor flagged rather than deciding**: one TRUE verdict
names `CACertificateService` — **a class with 0 grep hits in the repo** (the real
one is `CertificateAuthorityService`). Applying the named-artifact rule literally
flips it to FALSE. **Surface the boundary; don't silently pick a side.**
⚠️ Two other TRUE verdicts note the scenario's **UI half is untested by
anything** ("Retry bootstrap" button, the CA warning state) — TRUE on the
PHPUnit clause only.

🔑🔥 **The dominant cause across all six batches is one sentence pattern:
a v0.1 world that no longer exists.** doriath's admin settings page and vault UI
now render every surface those scenarios assert. **Six blanket spec-level
waivers, ~20 scenario waivers, all rotted the same way** — and the fix is usually
to *rewrite the reason*, not delete the waiver.

📌 **Method that made this auditable at all:** read the cited artifact, grep it
for the claimed assertion, confirm the suite runs it in THIS repo, and follow
every referral to its terminus. `phpunit.xml` here has BOTH `tests/Unit` and
`tests/unit` — case-differing dirs both in-suite, easy to miss.

## 🔴🔥🔥🔥 encryption-suites: 13 FALSE / 6 TRUE — total 61 of ~104 (≈59%)

**Most consequential — a DESTRUCTIVE action excused by a stale sentence.** The
waiver says *"No suite-revocation UI is built in v0.1"*. A full revoke flow ships
today in `src/App.vue:96-135`: button → confirmation card → **mandatory reason
field** → `POST /api/v1/suites/{id}/revoke`. Its fallback escape hatch is false
too — `doriath.postman_collection.json` contains **no revoke request at all**
(suites appear only as list/show/create/error).
🔑🔥 **The riskier the action, the worse a stale waiver is.** Audit destructive
flows first.

**NEW SHAPE — the reason names an HTTP STATUS the code never returns.** A waiver
claims *"HTTP 422 on POST /reinstate for a compromised suite"*.
`EncryptionSuiteController.php:280-284` catches `InvalidArgumentException` and
returns **400 — never 422** — and no test asserts either value for the compromised
case. 🔑 An exemption reason can be a directly falsifiable claim about the **API
contract**, checkable in one grep.

**The circular waivers form a CLOSED LOOP across two specs.** Three
encryption-suites waivers defer to `admin-settings` scenarios that are themselves
`@e2e exclude`d — and one of those points **straight back at encryption-suites**.
**Six scenarios, two specs, zero browser assertions, each excused by the other.**

⚠️ **Security-relevant absence**: the two pure-crypto contracts — the **4096-bit
key floor** and the **full X.509 DN** — are excused to "PHPUnit". But
`CertificateIssuanceService` (which owns `DEFAULT_DN`) **has no test class at
all**, and **no test asserts a GENERATED key's bit length**; the renewal tests
build **2048-bit fixtures themselves**. The nearest real assertion is CSR *ingest*
validation, not generation.
⚠️ Several TRUE verdicts still flagged untested clauses: CA bootstrap asserts
neither the 20-year/3-year lifetimes nor that the intermediate private key is
AES-encrypted; auto-renewal's "notify the admin" clause is verified by nothing —
`RenewIntermediateCertificate.php` contains **no notification code at all**.

## ⚠️ PRECISION CORRECTION: the rot is on the `@e2e` side, NOT `@spec`

Audited **mechanically, all 83 `@spec` waivers / 31 distinct reasons — 77 TRUE,
6 FALSE.** The 52-waiver **constructor-wiring family is genuinely true** (no
waived constructor contains any control flow or method call); the seed-guard
(10), store-passthrough (6) and structural singles all hold. Only one reason
string was false, covering 7 waivers.
🔑 **I had inferred rot from the 68-of-83 concentration on three reason strings.
That inference was wrong** — a bulk annotation pass can be bulk-CORRECT. The
measured rot is **`@e2e`: 61 FALSE of ~104 (~59%)**, with ~53 still unaudited.
🔑🔥 **Report the two populations separately.** Conflating them overstates the
problem and would have sent someone to rewrite 77 correct waivers.

## ✅ doriath PR #206 — false reasons replaced with the TESTS THEY CLAIMED

Merged, 27 checks green, **gate counts deliberately unchanged** — false greens
replaced by real ones, nothing untested annotated:
- **Newman folders 0 + 10** in doriath's *own* always-run collection — 24
  assertions, **verified executing in CI against a fresh instance**, not just
  locally.
- **`CertificateIssuanceServiceTest`** — the service owning `DEFAULT_DN` had **no
  test class at all**.
- 6 false waivers → real canonical anchors; **2 reasons rewritten honestly rather
  than deleted.**

🔴 **A 2026-07-18 silent-data-loss defect REPRODUCES TODAY.** Remove the issuance
reroute and PHP 8.4 / OpenSSL **mints a throwaway keypair** for a public-only
RSA-4096 key. That reroute fires on **every browser suite creation** — live, not
vestigial. A regression test now pins it.

⚠️🔥 **A parity assertion that was wrong ABOUT THE CODE**: it compared an
instance-wide `tableCount` against an **owner-scoped** endpoint. A direct DB count
(4, matching the gauge) settled it. 🔑 *"Had I 'fixed' the code to match my test,
I'd have broken a correct metric."* **When a new test disagrees with shipped code,
suspect the test first.**
⚠️ Pointing both host aliases at one origin made the **admin** teardown return
**403** — it executed as the non-admin. Host separation + a caller-identity
control are load-bearing.

## 🔴🔥🔥🔥 THE ROT IS FLEET-WIDE — and gate-19's counts are UNDERCOUNTS

| repo | waivers audited | FALSE |
|---|---:|---:|
| doriath (`@e2e`) | ~104 | **61 (~59%)** |
| **softwarecatalog** | 124 | **73 (58.9%)** |
| **nldesign** | 214 | **79 (37%)** |

🔑🔥 **Every false waiver suppresses a finding, so `gate-19: FAIL — 291` is a
FLOOR, not a total.** The fleet's coverage debt is larger than the gate reports.

New systemic causes beyond the seven shapes already recorded:
1. **Waivers terminating at Newman when `enable-newman: false`** — and the only
   place Newman is armed is a **RETIRED forge**. Every such reason fails
   "runs in THIS pipeline."
2. **26 waivers cite "vitest component tests" that do not exist** — the repo has
   exactly **two** mounted-component tests.
3. ⚠️🔥 **A Playwright spec file with ZERO runnable tests**: nldesign's
   `prometheus-metrics.spec.ts` is **135 lines of `// @e2e exclude` comments
   ending in `export {}`**. Six such files. **A file that runs nothing still
   satisfies "a test file exists".**
4. **15 blanket `## Purpose` waivers excuse 354 of 786 scenarios** in one repo.
   🔑 **Audit spec-level blanket waivers FIRST — one sentence silences hundreds.**
5. **Self-refuting**: `css-architecture` waives 52 scenarios as *"no testable UI
   surface in the admin settings page"* — **while its own spec file runs a test
   against that page.**
6. **A waiver citing a test that asserts the INVERSE of its scenario**
   (`marianne-font:32`).

## ⚠️🔥🔥 TWO GATE-PACKAGE PINS DISAGREE ABOUT WHICH GATES EVEN RUN

nldesign's `hydra-gates-ref: v1.5.0` sits **inside a comment block**, so the
shared workflow's **`@main` default applies**. Running at `v1.5.0` gave
**62/64 gates with gate-19 PASS**; at `@main`, **49/50 with gate-19 = 156**.
🔑🔥 **The pin changes the gate SET, not just counts** — a commented-out pin that
looks authoritative is worse than none. Always verify which ref CI resolves.

⚠️ Self-corrections worth keeping: an agent planted a true positive with a
**Python heredoc into a `.php` file** (violating the no-scripting-code rule) and
reverted via `git checkout`; and its first dark-mode probe **read `""` in both
states** — it compared nothing, found by RUNNING it rather than reading it.
⚠️ The shared dev container degraded again: five plain `curl /settings/user`
calls did not return within **300s**.

## 🔴🔥🔥🔥 THE NUMBER: 51 of 786 scenarios actually TESTED (6.5%) — waivers do 74%

nldesign, canonical `check_e2e_coverage.py` run read-only over the tree:
```
scenarios: 786
covered:    51  ( 6.5%)  ← backed by a RUNNING Playwright test
excluded:  585  (74.4%)  ← waived
uncovered: 150  (19.1%)  ← what gate-19 reports
```
🔑🔥 **gate-19's FAIL count is what is left after the waivers, not the debt.**
~37% of nldesign's waivers are false, so the real gap is far larger than 150.

**Nine blanket `## Purpose` markers account for 247 of the 585 exclusions (42%)** —
`css-architecture` (55), `token-sets` (53), `theming-sync` (51),
`prometheus-metrics` (43), then six smaller. **Six of 34 waiver-bearing specs are
waived 100% by a single line each.**

⚠️🔥 **`whole_spec_excluded` is the FIRST branch in the precedence chain**
(`check_e2e_coverage.py:214`), so it **overrides every per-scenario waiver
beneath it** — those are dead code the gate never consults. An agent's first
count was wrong because it subtracted them; measuring the checker instead of
reasoning about it gave 360, not 354.
✅ **The mechanism is documented and intended** (`:71` — a whole spec may be
excluded by a marker after `## Purpose`). **The defect is in the REASONS, not the
mechanism.** Do not "fix" this by attacking the feature.

⚠️ **Honest scope caveat**: in normal PR operation gate-19 is **diff-scoped** via
`HYDRA_GATE_BASE_REF`, so only ADDED/MODIFIED spec files are checked — these 585
are not all live blockers today; **they bite the moment a spec is touched.** That
qualifies the urgency, not the truth of the finding.
🔑 **Audit blanket spec-level markers FIRST** — highest scenario-per-line
leverage by an order of magnitude.

## ✅ SETTLED: archiving a change dir does NOT turn gate-46 red — the resolver FOLLOWS it

openconnector, measured: all **55** change dirs moved to
`openspec/changes/archive/2026-08-11-<name>/` (**893** `@spec openspec/changes/…`
tags) → **0 findings, identical to baseline.** Reproduced on a second tree
(22 → 22). Positive control fires both ways. **The earlier "archiving turns
gate-46 red en masse" claim was wrong; pipelinq's reading was right.**

## 🔑🔥🔥🔥 REAL COVERAGE IS BEING RECORDED AS AN EXEMPTION — the cheapest honest win

openconnector `prometheus-metrics/spec.md` waives **45 scenarios** claiming *"no
browser UI, verified by Newman"* — while `prometheus-metrics.spec.ts` has **7
RUNNING Playwright tests**, including the exact `expect(status).toBe(401)` check
it waives. `user-management-and-login` waives 12 against 6 running tests.
**16 of 37 e2e spec files carry ZERO `@e2e` anchors.**
🔑🔥 **Anchoring tests that genuinely exercise a scenario is RECORDING TRUTH, not
annotating debt** — the largest available gate-19 reduction, needing **no new
tests**. Do this before writing anything.

## 🔑🔥 SHARPER RULE: vague reasons rot, SPECIFIC ones hold

Across 36 markers / 335 scenarios: **every reason naming a concrete
`Class::method` was TRUE; every FALSE one was vague** ("covered by PHPUnit",
"unit-level (vitest)"). Worst: `xml-response` waives 13 citing a test file with
**no `extends TestCase`, in no testsuite, testing a COPY of the class it names**;
`object-service-shim` waives 10 against **a file that does not exist**.
📊 Scale: openconnector **1630 scenarios — 56 covered, 1213 excluded (74%)**;
opencatalogi **584 of 638 waived (91.5%), 13 covered**. ~46% of audited markers
false by weight.
⚠️ **Removing false waivers takes gate-19 360 → ~400** — honest, but a visible
regression someone must choose deliberately.

## ⚠️🔥🔥 A checker whose FIRST ARG IS THE LOG PATH wrote findings INTO SOURCE

`check_spec_anchors.py` takes the **log path** as argv[1]. Passing the file list
instead silently **appended findings into `lib/Capabilities.php`**, and the log
read **empty — a false "0 findings" indistinguishable from a pass.**
🔑🔥 **Run `git status` after invoking any gate helper directly.** A wrong
invocation can both fake a pass and corrupt a source file.

## ⚠️ NEVER hand-implement a framework interface in a test stub
A hand-written `implements IRequest` passed locally and **fatally killed all
three PHPUnit legs in CI**: locally `IRequest` comes from vendored
`nextcloud/ocp` (**21** methods), in CI from real Nextcloud (**23**). A *mock*
reflects whichever is loaded; a hand-written class cannot.

⚠️ opencatalogi: **10 of 12 gate-26 components are DEAD** — nothing executable
imports them (the manifest draws those pages through nc-vue's `CnIndexPage`) —
yet they are still being **maintained** (Vue 3 migration, a11y fixes, `@spec`
annotations as recent as 2026-08-09) **on components nothing can reach.** Honest
fix is deletion + spec reconciliation: a human call.

## 🔑🔥🔥🔥 QUANTIFIED: pathless reasons ~20% right · path-bearing ~85% right

docudesk, 47 waivers sampled — **25 TRUE / 22 FALSE**. The split is the rule:
**104 pathless *"verified by PHPUnit"* waivers were ~20% correct; 45 naming an
actual path were ~85% correct.** Four re-verified personally
(`random_bytes`, `excludeTypes`, `minConfidence`, `signing_enabled`) have **zero
occurrences under `tests/`**. Four more plus a requirements row rest on *"no
POST /api/consents endpoint exists"* — **`routes.php:45` routes it and
`ConsentControllerTest:188` tests it.**
🔑 **Triage by whether the reason contains a path. That one property predicts
~65 points of accuracy.**

## 🔑🔥🔥 A SELF-REFUTING whole-spec waiver — and why the count RISING is honest

docudesk `template-management/spec.md` carried **one whole-spec waiver
suppressing 45 scenarios**: *"no dedicated DocuDesk UI … covered by PHPUnit"*.
All three clauses false — the `/templates` UI ships, and **`templates.spec.ts`
was ALREADY ANCHORED TO THAT VERY SPEC**, green in CI.
🔑🔥 **A whole-spec waiver whose own spec is the target of anchors in the passing
suite refutes itself** — check for that first; it is a one-grep test.
✅ Removing it took gate-19 **375 → 414**. **The rise is the honest number**: 39
scenarios stopped being hidden, and 6 were closed by anchoring **already-green
tests, with no new tests written.**

⚠️ **Scenarios that CANNOT be covered, and must be counted separately:**
- docudesk: **46 of 375 are structurally unreachable from a browser** —
  `financial-document-field-extraction` (24) + `ai-gl-account-suggestion` (22)
  have backend routes but **no Vue component at all**.
- openbuild: **43 scenarios cannot run in openbuild CI** — `additional-apps`
  installs only openregister + docudesk, so the procest (20), openconnector (16)
  and nldesign (7) clusters **have no app to drive**.

⚠️ **Correction: gate-23 is NOT imminent.** CI runs `origin/main`, whose bake-in
epoch is **2026-10-03**; a local `.github` checkout said 2026-08-13 and was
stale. I relayed the alarm from the stale copy.
⚠️ Another near-miss false absence: an agent nearly filed *"no DELETE route
exists"* — **it exists at `routes.php:884`**; the first grep missed it.
*"Reading the file, not the grep, is what caught it."*

## 🔴🔥🔥🔥 "ANCHOR EXISTING TRUTH" NEEDS A TEST-BODY CHECK — the grep is not enough

The technique (find waivers hiding real coverage, anchor the passing test) is
sound **and I propagated it to six agents with a fatal gap**.

decidesk hit a waiver that looked identical to the openconnector win: reason
naming a **future action** (*"e2e added in apply phase - spec-only PR"*), the
change **archived weeks earlier**, and `grep -rl <capability> tests/e2e/` **HIT**.
🔑🔥 **The hit was an explanatory COMMENT inside a test about budget allocation.**
The two waived scenarios (*"a forged scope or status is ignored"*, *"the manifest
declares exactly the two low-trust creates"*) had **zero** relevant hits — `low-trust`
appears nowhere in `tests/`; the one `forged` hit is a Newman assertion about a
different capability.

🔑🔥🔥 **Those waivers are false in the WORSE direction: the promised tests never
arrived.** Anchoring on that grep would have **closed a finding by annotating
untested code — reproducing gate-19's own defect (.github#343) by hand.**
✅ **Rule: verify the TEST BODY, not the grep.** openconnector's case was sound
because `prometheus-metrics.spec.ts` contains **7 running tests including the
exact `expect(status).toBe(401)` the spec waived** — the assertions were read.
✅ Corollary: expect **both** directions. Some waivers hide real coverage (anchor
them); some hide a real gap (**the count RISES, and that is honest** — docudesk
375 → 414).

## ⚠️ `git ls-tree` EXITS 0 WHEN IT FINDS NOTHING
Verifying the `node_modules` symlink was gone, an agent's `&&`-chained check
**could never have reported failure**. Caught and re-run with a positive control
(`package.json` proves the check can find something; the old commit provably
carried the `120000` blob; the new tip returns nothing).
✅ **decidesk#454 MERGED — the symlink is off `development`.**
🔑 Nth instance: **a command that exits 0 on "not found" makes an absence check
vacuous.** Always pair it with a positive control.

📊 decidesk gate-19: **984 findings over 71 capabilities**, top —
`p3-citizen-participation` 90 · `p4-integration` 59 · `p4-collaboration` 55 ·
`p2-meeting-management` 54. **392 `@e2e exclude` waivers** ⇒ ~145–230 suspect at
the fleet rate; 4 already confirmed false. **27 of 30 spec files already carry
anchors**, so decidesk is NOT in the openconnector shape at file level.

## 🔴🔴 2026-08-11 — THE RULE ITSELF NEEDED REFINING: a TEST-ARTIFACT reason held, and was still false

The rule above says **reasons naming a TEST ARTIFACT hold; reasons naming a STATE
OF THE WORLD rot** (path-bearing ~85% correct, pathless ~20%). That ranking is
still right, but it is **not a guarantee**, and openregister produced the
counter-example.

`openspec/specs/integration-maps-overview/spec.md` — **all 6 scenarios excluded,
all 6 citing the same test class**:

```
#### Scenario: Markers extracted from object geometry
- THEN each geometry-bearing object MUST yield a {id,label,lat,lng,...} marker
- @e2e exclude  Backend marker extraction; covered by `MapsOverviewServiceTest`.
```

**It yielded none, ever.** `MapsOverviewService::queryPoints()` returned
`{"points":[],"count":0}` for every register/schema. `MapsOverviewServiceTest` was
green for its whole life because **its double returned plain arrays — a contract
`findAll()` does not have**. One `@return ObjectEntity[]` on
`RenderObject::renderEntities()` refutes all six exemptions at once. Proven: with
the fix removed, the new test fails and **the old one stays green**.

🔑 **THE REFINEMENT: a test-artifact reason TRANSFERS the claim to a named test —
it does not VERIFY it.** It is only ever as strong as the contract that test's
doubles assert. **A mock encoding the wrong collaborator contract makes the test
green, the exemption defensible, and the gate quiet, all at once.**

✅ **Practical check, cheap and mechanical:** for every
`@e2e exclude … covered by <SomeTest>`, open `<SomeTest>` and ask what its doubles
**return**. If a double hand-builds the collaborator's shape, compare that shape
against the collaborator's **declared return type**.

⚠️ Two things compounded it, and both generalise:
1. **The spec legitimised the failure mode in advance** — *"the response MUST be a
   uniform point list (**empty when nothing is readable**)"*. A permanently-empty
   list satisfies that sentence, so the honest case and the broken case are
   **byte-identical at HTTP 200**.
2. **The two gates disagreed and the "covered" reading won.** Because `.github#345`
   scores an exclude as *positive* coverage, gate-19 recorded these 6 as covered
   while **gate-25 flagged the same endpoint as contract-untested**. 🔑 When two
   gates disagree about one endpoint, the pessimistic one is the one to believe.

See [[every-coverage-number-is-a-floor]] — same session, same direction:
every mechanism found made the number **smaller** than the truth.

- Second instance, around 20 Sep 2026, portaliq. An earlier lane argued that `register()` authenticates through a proof-of-work nonce in ChallengeService that gate-9 could not see, and drafted an `exclude` reason. A later lane tested the claim. The issuer stored nothing, so verification hashed the caller's own nonce: `i-was-never-issued-by-this-server` solved in 2,016 hashes and could be replayed indefinitely. Fixed by signing the nonce with its surface and an expiry. Treat a previous lane's reassurance as something to test.
