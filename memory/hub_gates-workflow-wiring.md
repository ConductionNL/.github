---
name: hub_gates-workflow-wiring
description: "CI wiring that silently removes a gate: triggers, permissions, needs chains, required contexts, cancelled or startup-failed runs, hydra-gates ref pinning, toolchain and dependency floors"
metadata:
  type: reference
  node_type: hub
  hub: dead-gates
  visibility: public
---
# Gates: workflow wiring

**Belongs here:** a gate that never ran because of how the workflow is wired: triggers and branch filters, caller permissions, `needs:` chains and `if:` guards, required status contexts, branch protection, cancelled / startup-failed / not-yet-spawned jobs, `hydra-gates-ref` pins and the floating-caller / pinned-callee split, CI toolchain and dependency floors.

**Not here:** reading what a CI log or check list says → [[hub_ci-lies]] · release and branch-protection policy → [[hub_release-and-branch-protection]] · a gate that ran over an empty scope → [[hub_gates-scope-and-baselines]] · a gate whose own logic is wrong → [[hub_gates-detection-logic]]

Part of [[dead-gates]].

## Contents

- 1. Caller `permissions:` too narrow → startup_failure, ZERO jobs (08-03)
- 2. Wrong org ref → workflow never resolves, ZERO jobs on 14 of 16 repos (2 MONTHS)
- 3. A gate that was RED ON ARRIVAL never gets turned on
- 4. The runner aborts before its summary
- 5. `pull_request: types: [opened, reopened]` → checked ONCE, at open (08-03)
- 6. A CANCELLED run is not a verdict, and concurrency creates them
- 7. A gate in a DIFFERENT WORKFLOW than the one you are watching (08-04)
- Related but distinct — gates that run and still tell you nothing
- 9. CodeQL default setup — a repo that LOOKS CI-covered while nothing builds it (2026-08-04)
- 10. `check-branch` permanently red where the required branches do not exist
- 11. Mismatched required status contexts — permanently PENDING (2026-08-04)
- The three shapes, and why they are one disease
- 12. Trigger/branch mismatch — a REAL workflow that never fires (2026-08-04)
- 🔴🔥🔥 Variant 14 (2026-08-04) — a CANCELLED E2E lets the aggregator report SUCCESS
- 🔴🔥🔥 Variant 16 — a FAILING GRANDPARENT silently DELETES a job
- 🔴🔥 Variant 17 — `upload-artifact@v4` SKIPS DOTFILES and WARNS instead of failing
- 🔴🔥 Variant 18 — a workflow with NO `push:` trigger, invisible on PRs
- 🔴🔥🔥🔥 Variant 20 (2026-08-05) — THE WHOLE FLEET PINS A GATE-SCRIPT REF THAT PREDATES EVERY FIX
- 🔴🔥🔥🔥 Variant 21 (2026-08-05) — a STARTUP-FAILED run reports `failure` with ZERO JOBS
- ⚠️🔥🔥 A FIX THAT EXISTS ONLY ON `main` IS ABSENT FROM EVERY TAG
- ⚠️ `--require-full-coverage` flipped ON at 13:52Z (`f7eaf2af`) — the fleet's second outage today
- 🔴🔥🔥 Variant 27 — a STACKED PR onto a feature branch gets **ZERO CHECKS**
- 🔴🔥🔥 Variant 28 — a RENAMED BRANCH keeps its old check verdict, because checks bind to the SHA
- ✅ petstore `main` was a SECOND dead pin — closed 2026-08-05T18:22:36Z
- ✅ RESOLVED 2026-08-05 — all 23 repos on `hydra-gates-ref: v1.3.0`, gates enabled
- ⚠️ `cancelled` at exactly 45m16s is the shared workflow's `timeout-minutes: 45`
- 🔴🔥🔥🔥 `require-full-coverage: false` IS the silent-green switch — openregister proved it
- ✅ THE PAYOFF — v1.3.0 turned a wall of noise into ONE real failure
- 🔴🔥🔥🔥 Variant 31 — a gate job that HAS NOT SPAWNED YET looks exactly like one that does not exist
- 🔴🔥🔥 Variant 32 — a repo's OWN drift guard, wired only into a script NO workflow runs
- 🔴🔥 Why Hydra Gates was absent on some repos — the FIRST term of the guard
- ⚠️🔥 npm 10 vs npm 11 disagree about OPTIONAL PEERS — a lock regenerated locally breaks CI
- 🔴🔥🔥🔥 Variant 33 — a standing RELEASE PR makes every `development` PUSH run cancel itself
- ✅✅ THE KEYSTONE LANDED — v1.5.0, measured on the SAME 22 trees per version
- 🔴🔥🔥🔥 THE FLOATING/PINNED SPLIT, ACUTE — `@main` calls scripts only the NEWEST TAG ships
- ⚠️ Independent confirmation of the fleet gate breakage, with a timestamp
- ✅ THE FIX FOR THE FLOATING/PINNED SPLIT: a PREFLIGHT that names it
- The floating-caller / pinned-callee contract (2026-08-05/06)
- ✅✅ THE PAYOFF — v1.5.0 now STATES ITS OWN LIMITS in the log
- 🔴🔥🔥🔥 NONE of the e2e work can block a merge — 0 of 20 repos require it
- ⚠️🔥 A `fix/**` branch gets NO CI ON PUSH AT ALL
- 🔴🔥🔥🔥 Variant 35 — a DEV-ONLY CVE silently DELETED the whole test tier, and I reported the result as GREEN
- ⚠️ `roave/security-advisories` cuts BOTH ways
- 🔴🔥 Variant 36 — a GITHUB PLATFORM OUTAGE is indistinguishable from a code failure
- 🔴🔥🔥🔥 Variant 38 — a DEPENDENCY raised its floor and 3 repos began testing an IMPOSSIBLE configuration
- 2026-08-08 — variant 39: a checker that EXISTS but has ZERO CALLERS (doriath, 20,433 hidden)
- 2026-08-08 — variant 40: a PR BASED ON A FEATURE BRANCH is gated by NOTHING
- 2026-08-08 — 🔑🔥 A DEP BUMP VERIFIED ON THE WRONG TOOLCHAIN IS NOT VERIFIED
- 2026-08-08 — 3 repos are PINNED at gates v1.3.0, so gate-46 CANNOT RUN there — and the pin was RIGHT when written
- 2026-08-08 — RULE: repos NEVER pin the gates, always track newest (Ruben)
- 2026-08-08 — 🔴 FOUR pipelines on `main` that have never produced a verdict
- 🔑🔥🔥 2026-08-10 — A WHOLE-JOB DEATH IS NOT A "NAMED REFUSAL"
- ⚠️ Three ways a "failure" is not a verdict about the code
- 🔥🔥🔥 gate-33 axe-core COULD NEVER HAVE RUN — in ANY repo. Fixed in .github#338
- ✅ FLEET SCAN CLEAN: the stable31 defect was zaakafhandelapp-only

## 1. Caller `permissions:` too narrow → startup_failure, ZERO jobs (08-03)

[[caller-permissions-ceiling-kills-reusable-workflow]] — a
`permissions:` block on a workflow that CALLS a reusable workflow is a
**ceiling**. `contents: read` "least privilege" killed hermiq's whole quality
pipeline on every branch including development. **A startup failure never
appears in `gh pr checks`, so the PR reads green.** 9 phpcs errors landed in the
window. Detect with `gh run list --workflow "..."` → `startup_failure`.

## 2. Wrong org ref → workflow never resolves, ZERO jobs on 14 of 16 repos (2 MONTHS)

[[fleet-ci-dead-two-months-wrong-org-ref]] — 🔑🔥 tell: `gh run list`
shows the **RAW PATH as `name`** when a workflow never resolved. ⚠️ any audit
must use `?ref=`.

## 3. A gate that was RED ON ARRIVAL never gets turned on

[[shared-e2e-job-never-succeeded-and-irepairstep-rbac]] — the shared
E2E job had never once succeeded, so nobody noticed it was meaningless.
⚠️ "3 repos fail identically" is **correlated evidence dressed as a control**.
Also: `IRepairStep` runs with NO user session → every IRepairStep-seeded app has
a broken fresh-install path under OR RBAC.

**Fixed** for OR: [[or-playwright-gate-now-live]] — the fix was a
SECOND config (`tests/e2e/ci/`); the workflow resolves
`<test-path>/playwright.config.ts` first. ⚠️ a fixture schema must list EVERY
action.

## 4. The runner aborts before its summary

[[hydra-gate-runner-set-u-abort-reads-as-green]] — an aborted
hydra-gate run reads as GREEN. **Never accept a run without its summary line.**

---

## 5. `pull_request: types: [opened, reopened]` → checked ONCE, at open (08-03)

nc-vue. Every commit pushed *after* the PR opened — review fixes, conflict
resolutions, **the merge commit** — ran nothing, while the PR still showed the
green tick its FIRST commit earned and `gh pr view --json mergeStateStatus` said
`CLEAN`. Masked for `feature/**`, `bugfix/**`, `hotfix/**` by the `push` trigger
and masked for nothing else, so `fix/**` (one of the commonest prefixes) merged
on stale checks. Fixed by adding **`synchronize`** (nc-vue#592).

🔑 Adding prefixes to `push` is the WRONG fix — that list can never be complete
and each omission fails silently. `synchronize` covers every branch name.

🔑 Symptom to recognise: `gh run list --branch X` whose newest run's `headSha` is
**not** the branch head. Compare them, always.

⚠️ Same repo already carried the sibling defect one axis over: `feat/vue-3`
missing from `pull_request.branches` let PRs merge into it with ZERO checks. That
one is *which branches*, this one is *which events*.

## 6. A CANCELLED run is not a verdict, and concurrency creates them

`concurrency.group` + `cancel-in-progress: true` means a push-triggered and a
pull_request-triggered run for the SAME sha cancel each other, and a later push
cancels the earlier run. Seen 3× on 08-03 (or#2309, or#2311, or#2312).
🔑 When reading a run list, **filter `conclusion != "cancelled"` and match on the
head sha** — otherwise you read "cancelled" as failure, or miss that a sibling
run for the same commit succeeded.

---

## 7. A gate in a DIFFERENT WORKFLOW than the one you are watching (08-04)

hermiq: I fixed and watched `Code Quality` go green across 31 jobs, six times,
while **`l10n coverage` was red on development the whole time** — a separate
workflow, red since my own #135 added a Vue string without its `l10n/en.json`
entry. It also blocked an unrelated dependabot PR that rebased onto the red
development and inherited the failure.

🔑🔥 **`gh pr checks` lists every workflow; a single `gh run view` lists one.**
After merging, enumerate ALL workflows on the branch, not the one you just
touched:
`for wf in ...; do gh run list --branch development --workflow "$wf" ...; done`
⚠️ filter `status=="completed" and conclusion!="cancelled"` or the newest row is
often a still-running or cancelled one and reads as "no result".

## Related but distinct — gates that run and still tell you nothing

- ⚠️🔥 **A brand-new gate can be broken on arrival for a reason unrelated to any
  repo's code.** 08-03: the shared `quality.yml` gained a Frontend Build job
  whose last line was `tr '\0' '\n' < files.z | head -40` under `set -o
  pipefail` — `head` closes the pipe, `tr` dies of SIGPIPE, **exit 141**, job
  fails. Fires only when the producer is still writing as head leaves, so
  openregister (<40 build outputs) passed and nextcloud-vue (thousands) failed
  every run. Fix: `sed -n '1,40p'` (reads to the end). Same file had the nastier
  variant `grep … | head -1 || echo "0"` for coverage — the `||` does not rescue
  the value, it APPENDS "0", so the arithmetic gets `"1234\n0"`; a WRONG number
  nobody re-checks. Use `grep -m1` and delete the pipe. (dotgithub#134)
  🔑 `| head` inside `pipefail` is a latent bug that scales in with output size.

- ⚠️ a red `Security (composer)` makes E2E report **`skipped` not `failure`**;
  `!cancelled()` means red php-quality does NOT block
  ([[roave-security-advisories-pinned-stale]]).
- ⚠️ CI ≠ local container: see `quality-tooling.md`. 08-03 example — a mock of a
  magic `__call` getter passed locally against `tests/Stubs/` and threw on all 6
  CI matrix legs ([[mcp-bridge-drops-undeclared-descriptor-keys]]).

## 9. CodeQL default setup — a repo that LOOKS CI-covered while nothing builds it (2026-08-04)

Found independently by two agents on two repos (hrmq, GDPRdesk).

**CodeQL "default setup" runs from a GitHub-MANAGED dynamic workflow that exists nowhere in the
repository.** So:

```
gh api repos/<org>/<repo>/contents/.github/workflows   -> 404   (no files at all)
gh api repos/<org>/<repo>/actions/workflows --jq .total_count -> 2   (CodeQL + Dependabot)
```

🔑 **"no workflow files" and "no checks" are INDEPENDENT facts.** Confirming the first tells you
nothing about the second. Only `gh pr view <n> --json statusCheckRollup` on a live PR answers it,
plus `gh api repos/<org>/<repo>/code-scanning/default-setup --jq .state`.

🔑🔥 **The dangerous direction is the inverse**: a repo shows a green CodeQL tick and therefore
*looks* gated, while **no build, no test, no lint and no licence job exists anywhere**. A green
CodeQL is a security-scan verdict — it is **not** evidence the code compiles, and it would not go
red if a dependency upgrade broke the app.

⚠️ I briefed an agent to write "no checks of any kind" into a PR body. It checked, found CodeQL
running, and **rewrote the wording rather than commit a falsehood to the permanent record** —
"no build/test/lint CI", naming CodeQL and stating explicitly that it would not catch a breaking
upgrade. That refusal was correct.

**Pre-flight to adopt:** `gh api repos/<org>/<repo> --jq .archived` before starting work on any
repo. An archived repo accepts reads and refuses every push with HTTP 403 — one agent burned a
full install + build + baseline cycle before discovering it.

## 10. `check-branch` permanently red where the required branches do not exist

`check-branch` demands `development` / `documentation` / `hotfix/*`. In a repo without those
branches it fails on **every** PR, so it gets routinely admin-merged over (GDPRdesk PR #5 merged
with `check-branch FAILURE`) or worked around by renaming a branch (#6 closed, reopened as #7).

🔑🔥 **An always-red gate trains everyone to ignore it** — so when it finally fails for a real
reason, nobody looks. Same disease as a green-but-dead gate, opposite symptom.

## 11. Mismatched required status contexts — permanently PENDING (2026-08-04)

pipelinq's `development` required the contexts **`PHP Quality`, `Frontend Quality`,
`Branch Policy Check`**. The workflow actually emits **`quality / PHP Quality (phpcs)`** and
27 siblings. **None of the three required names matches any real job**, so they can never report:
every PR sits **`BLOCKED` forever** and ships only by `--admin`.

```
gh api repos/<o>/<r>/branches/development/protection --jq '.required_status_checks.contexts'
gh api repos/<o>/<r>/actions/runs/<id>/jobs --jq '[.jobs[].name]'
```

🔑🔥 **The required-checks list reads as strict while providing zero protection**, and because
admin-merge becomes the only way to ship anything, the workaround becomes routine and invisible.

## The three shapes, and why they are one disease

| shape | symptom | example |
|---|---|---|
| **falsely green** | a check reports success while gating nothing | CodeQL default setup on a repo with no build/test/lint |
| **falsely red** | a check fails on every PR for a structural reason | `check-branch` where `development` does not exist |
| **permanently pending** | a required context matches no emitted job | pipelinq's three legacy contexts |

🔑🔥 **All three converge on the same end state: the merge decision stops depending on the
checks.** Falsely-green is trusted and shouldn't be; falsely-red and permanently-pending are
routinely overridden until overriding is habit. The pending variant is arguably worst — it *looks*
like the strictest configuration of the three.

## 12. Trigger/branch mismatch — a REAL workflow that never fires (2026-08-04)

**`tilburg-woo-ui`** has a genuine Docker build workflow. Its `pull_request` trigger lists base
branches that **do not include `main`** — which is what its PRs actually target. The workflow
never fires; only CodeQL reports.

🔑 From the check list this is **indistinguishable from CodeQL-only**. The workflow file exists,
looks maintained, and is inert.

**`hydra` is worse: no CI signal on GitHub at all.** Its `codeql.yml` is a self-documented
placeholder that never fires, and `code-quality.yml` triggers on `types: [opened, reopened]`
**without `synchronize`** — so **zero checks appeared on all six recent PRs sampled**. Its real CI
lives on the Codeberg mirror, so this may be intentional; but on GitHub a hydra PR is completely
unchecked.

**No CI at all:** `spectr`, `sapp`, `market-intelligence`, `purchaseq` (archived),
`financeq` (archived).

## 🔴🔥🔥 Variant 14 (2026-08-04) — a CANCELLED E2E lets the aggregator report SUCCESS

pipelinq `development`, run `30887415489`:

| job | conclusion | duration |
|---|---|---|
| `E2E Tests (Playwright)` | **cancelled** | **45 min** = the `timeout-minutes` cap |
| `Quality Report` | **success** ✅ | 0 min |

🔑🔥 **A cancelled job is not a failure, so a `needs:`-style aggregator passes over it.** The repo
therefore showed a **green Quality Report standing on an E2E that never finished** — the gate
gated nothing, and the rollup looked fine.

✅ Fixed by pipelinq #675 (parallelisation): E2E now returns a **real verdict in ~20 min**
(`failure`), and Quality Report correctly goes red with it. Failures also fell **105 → 39**
(baseline `30801846718`: 85 passed / 105 failed → 131 passed / 39 failed, all 39 pre-existing).

🔑 **Merging an honest RED over a false GREEN is the right trade** when the green rests on a job
that never produced a verdict. State it explicitly on the PR.

⚠️ Same run family also showed: **~65 of 131 "passing" specs still pass against a 0-byte bundle**
(truncation control `30890442883`) — they assert a URL or "no Internal Server Error", which the
PHP shell satisfies alone. **A green count is not a coverage count.**

🔑🔥 **One selector wore the costume of twenty feature bugs.** `navClick` expanded nav groups via
`a[href="#"]`, but group captions had gained real routes; 4 of 6 groups never expanded, leaves
stayed `hidden`, and every failure was reported against the *leaf*. I had diagnosed these as ~59
independent feature defects. **When many failures share one shape (`element not found`), suspect
one traversal bug before believing in many product bugs.**

## 🔴🔥🔥 Variant 16 — a FAILING GRANDPARENT silently DELETES a job

`Coverage Baseline Check` vanished from procest's runs for **5 consecutive push runs**, ratchet
silent. Cause: **no status function in the `needs` chain ⇒ an implicit `success()` over the whole
closure**, so a failing **PHPMD** — a *grandparent*, not the direct dependency — removed the job.
No red, no skip, no trace. ✅ `.github#156`.

## 🔴🔥 Variant 17 — `upload-artifact@v4` SKIPS DOTFILES and WARNS instead of failing

The `coverage-baseline` artifact **never existed**: it is a **dotfile** (`.coverage-baseline`), and
`upload-artifact@v4` silently omits hidden files, warning rather than failing. **The gate's own
error told you to fix it with a file it had declined to produce.** ✅ `.github#156`.

## 🔴🔥 Variant 18 — a workflow with NO `push:` trigger, invisible on PRs

softwarecatalog's caller had only `pull_request:`. **SBOM, Features Extract and the coverage
ratchet had not run since 2026-03-19** — five months. Undetectable from PR runs, because on a PR
those three are *correctly* skipped, so every Quality Report looked complete. ✅ #432 merged; the
first push run in five months is green.

⚠️ Related: **5 of 22 post-merge push runs were killed by concurrent PR runs in 3 s–5 min**,
silently voiding push-only gates. The shared `concurrency` block is the cause; untouched.

## 🔴🔥🔥🔥 Variant 20 (2026-08-05) — THE WHOLE FLEET PINS A GATE-SCRIPT REF THAT PREDATES EVERY FIX

**All 22 repos pin `hydra-gates-ref: v1.0.1`** in their `code-quality.yml` caller. That tag predates
`.github` **#147, #148 and #149**. So **16 gates are DEAD in CI in every repo simultaneously** —
including gate-7 (no-admin-idor), the very gate whose absence produced a green tick over 11 real
unguarded IDOR endpoints (variant 13).

🔑🔥 **Every gate fix merged today was running NOWHERE.** A whole day of gate repair landed in
`.github@main` while all 22 consumers stayed pinned to a tag from before it. Filed `.github#159`.

🔑 **A pinned ref is a SILENT expiry date on every fix you ship upstream.** Fixing a shared
workflow is only half the change; the other half is the consumers, and nothing goes red to tell
you. Pair every reusable-workflow fix with a consumer-ref sweep, or measure the fix at a consumer
before believing it is live.

⚠️ Full-tree measurement across the 21 non-openregister repos: **276 failing gates / 5,147
findings**. The two biggest classes are gate-46 (2,185 across 20 repos) and gate-40
form-label-association (977).

## 🔴🔥🔥🔥 Variant 21 (2026-08-05) — a STARTUP-FAILED run reports `failure` with ZERO JOBS

For **18 minutes** (13:29:41Z → 13:47:44Z) the ENTIRE fleet's CI was down and it looked like
ordinary red. `.github` commit `d68fb727` (PR #161, axe scoping) made the shared
`quality.yml` **unresolvable to GitHub**. Every `code-quality` run created in that window
startup-failed **in every repo**, including branches with no `.github/` changes.

🔑🔥 **It reports `conclusion: failure`.** A reader who checks only the conclusion sees a normal
red and starts debugging their own diff — which is exactly what the whole fleet's agents were
about to do. The failure is not in the pipeline; **there is no pipeline.**

### The two discriminators

1. **The run's `name` is the RAW PATH** (`.github/workflows/code-quality.yml`) instead of the
   workflow's `name:` (`Code Quality`). GitHub never resolved the file, so it never learned the
   name. **This field is the cheapest tell there is.**
2. **`jobs == 0`.** Same repo, callers untouched, 11 minutes apart: 13:22:46Z → **28 jobs**;
   13:33:34Z → **0 jobs**.

Secondary: `gh run rerun` refuses it (*"workflow file may be broken"*), and
`created_at == updated_at`.

✅ Fix: `.github` **#166** reverted it, merged 13:47:44Z. Verified by the job count, not the
conclusion — **0 → 21 jobs**.

### Why the cause was not findable by reading

The file **parses fine** — including under a strict loader with duplicate-key detection (GitHub
rejects duplicate keys; `yaml.safe_load` silently keeps the last, so a plain parse proves nothing).
So the rejection is **above YAML syntax**. The change added 2 `workflow_call` inputs (43 → 45) and
grew the file 207,576 → 224,420 bytes; **neither is yet proven to be the cause.** Revert first,
diagnose on a branch — an outage is not the place for a hypothesis.

🔑 **"Count the JOBS, not the conclusions" now has a second, worse case.** The first was a skipped
producer silently deleting a dependent job. This one deletes *every* job in *every* repo at once,
and still prints red.

🔑 A **caller-side** change cannot cause this, so if several unrelated repos go red in the same
minute, **suspect the shared workflow, not the diffs** — uniformity across independent inputs means
the instrument, not the subject.

## ⚠️🔥🔥 A FIX THAT EXISTS ONLY ON `main` IS ABSENT FROM EVERY TAG

**`gh_slugify` is in NO released hydra-gates tag** — not v1.0.0, v1.0.1, v1.2.0 or v1.3.0. Proven
by running v1.0.1 and v1.3.0 against the same branch: **byte-identical verdicts.**

🔑🔥 So the variant-20 remedy is only PARTLY effective: repinning consumers delivers the fixes that
were TAGGED, and silently omits everything that only ever landed on `main`. **Diff each tag against
`main` before choosing a ref**, and prove the bump changed a gate's BEHAVIOUR — identical verdicts
between two refs means the bump delivered nothing.

⚠️ Corollary: a count measured with a locally-patched script is NOT the count CI produces. Those
gate-46 numbers were taken WITH `gh_slugify`; CI runs without it, so fleet totals are **understated
by ~73** (openconnector 42 measured vs 109 in CI).

## ⚠️ `--require-full-coverage` flipped ON at 13:52Z (`f7eaf2af`) — the fleet's second outage today

Every repo still on `hydra-gates v1.0.1` went red on **every branch** simultaneously, because
v1.0.1 has no `_skip` vocabulary to declare gates 4/24/33 not-applicable. It **passed on
pre-13:52Z base runs**, so it reads exactly like a regression the PR author caused — two agents
nearly attributed it to their own diffs. 🔑 Control that settles it: **decidesk #407 is PHPMD-only
with zero npm changes and shows the identical failure.** Fix = pin v1.3.0.

## 🔴🔥🔥 Variant 27 — a STACKED PR onto a feature branch gets **ZERO CHECKS**

launchpad #53 was stacked on #51, so its base is a feature branch and the `code-quality` workflow
**never triggered**: `0 checks`, no verdict of any kind. 🔑 That is not green, and a checks-count of
zero renders in the UI much like "nothing to report". Same family as variant 21 (`jobs == 0`) —
**always distinguish "passed" from "was never asked".**

## 🔴🔥🔥 Variant 28 — a RENAMED BRANCH keeps its old check verdict, because checks bind to the SHA

Renaming a branch and reopening a PR keeps the **same commit SHA**, so
`gh pr view --json statusCheckRollup` still returns the check that ran under the OLD branch name.
For a policy check that reads `github.head_ref`, that is a permanent stale FAILURE on a PR that
actually passes.

Measured: petstore PR #31 (`fix/*` head) → `branch-protection` **failure**, run 31032218982.
Renamed to `hotfix/*`, reopened as #32 → a NEW run 31032818607 **succeeded** — but the rollup on #32
still showed the old failure, because both are attached to sha `f1630bd3`.

🔑 **`statusCheckRollup` is SHA-scoped, not PR-scoped.** When a check's verdict depends on branch
NAME, base branch, or anything else outside the tree, confirm by listing the WORKFLOW's runs
(`gh run list --workflow=… --json headBranch,conclusion,createdAt`) and reading the one whose
`headBranch` is current. Same discipline as "count the jobs, not the conclusions".

✅ Fleet branch policy (shared `.github` `branch-protection.yml`): **→ `main` requires `beta` or
`hotfix/*`; → `beta` requires `development`, `main`, `master` or `hotfix/*`.** A `fix/*` or `feat/*`
head into `main` is rejected. Rename to `hotfix/*` and reopen rather than admin-overriding a policy
that is doing its job.

## ✅ petstore `main` was a SECOND dead pin — closed 2026-08-05T18:22:36Z

The org-wide sweep of all 384 repos found only 18 carrying nc-vue on `main`/`master`, with exactly
two anomalies: **petstore `main` @ `3.0.0-vue3.4` (E404, genuinely dead)** — now repinned to
`2.2.0-vue3.3` via #32, cold `npm ci` exit 0, dead lockfile refs 3 → 0 — and **zaakafhandelapp
`main` @ `github:ConductionNL/nextcloud-vue#14572a47`**, a raw commit SHA that still RESOLVES, so
stale rather than broken. 🔑 **A `development`-only sweep would have missed both**; default-branch
pins need their own pass.

## ✅ RESOLVED 2026-08-05 — all 23 repos on `hydra-gates-ref: v1.3.0`, gates enabled

Verified by direct config read of every repo's `development`.

### ❌ My "10 repos have NO Hydra Gates job" was WRONG

I derived it from the JOBS present in each repo's latest run. On `development` **22 of 23 already
had `enable-hydra-gates: true`**; only **hrmq** genuinely lacked it. The others' jobs were *absent
from the run*, not absent from the config — i.e. **deleted** (variant 16: an upstream failure
silently removes a dependent job). 🔑 **"No job in the run" and "not enabled" are different
diagnoses with the same appearance** — read the CONFIG, and read it on the branch the PRs target
(I had partly been reading `main`).

### The confirmed mechanism, with the tag contents

`.github@f7eaf2a` (#164), **13:52Z**, flipped `hydra-gates-require-full-coverage` to default
**true**. That flag needs a gate to DECLARE itself not-applicable, and that vocabulary ships in the
**pinned package**:

| tag | `_skip` calls |
|---|---|
| v1.0.1 | **0** |
| v1.2.0 | **0** |
| v1.3.0 | **36** |

Reproduced byte-for-byte on a blocked PR: **v1.0.1 → exit 98, `COVERAGE: 59 of 61`,
`DID NOT RUN: 24 33`** (identical to its CI log); **v1.3.0 → exit 0.**

### 🔴🔥 A WAIVER made the same real defect green in one repo and red in another

hermiq and openconnector have the **identical** structural gate-24 gap. hermiq is honestly RED;
**openconnector was green only because `require-full-coverage: false` disabled the assertion.**
🔑 Same finding, opposite verdict, decided entirely by a config flag. openregister's waiver was
REMOVED (measured green without it).

### 🔴🔥 gate-4 on hrmq was REAL, and dead in the classic way

**No `composer.lock`** ⇒ `composer audit --locked` cannot run, and **bare `composer audit` exits 0
saying "skipping audit"**. A security gate reporting success having audited nothing. → hrmq#73.

### ⚠️ gate-8 FP mode — it does not read the CALLER

13 hrmq findings, all false. The gate flags `catch (\Throwable) { return null; }` without checking
what the caller does; every caller here is fail-**closed** (`if ($x === null) return 404`),
deliberately collapsing deny and not-found so the endpoint is not an existence oracle. **Exactly
inverse to decidesk#45**, which was the real thing. → .github#158.

### ⚠️🔥 ARCHITECTURE: `quality.yml` is `@main` while the package is PINNED

Three desyncs in one day, all this shape. The decisive one: **#168 made the workflow execute
`gates/hydra-gates/scripts/axe-run.cjs` BY PATH inside the pinned package** — an unversioned
interface between a floating caller and a pinned callee. 🔑 **Pin both from one tag, or float
both.** A moving `v1` does not fix it. → .github#159.

⚠️ **v1.4.0 exists** (`46cc1c8`) and adds `gh_slugify` (#165), which is in no earlier tag. It
**changes gate-46 verdicts across 22 repos**, so it needs its own measured rollout — not a
drive-by bump.

### Two harness errors an agent caught in its own work

- **`ajv` absent locally** made gate-22 look "newly firing in 8 repos". Re-measured with ajv it
  **passes everywhere** — the corrected delta is the opposite: 12 repos LOSE a gate-22 failure.
  🔑 A missing local dependency manufactures findings CI will never produce.
- **`comm` on numerically-sorted lists** silently yields wrong set differences (`comm` requires
  lexical sort). Redone with membership tests.

## ⚠️ `cancelled` at exactly 45m16s is the shared workflow's `timeout-minutes: 45`

Not a verdict — **and it also kills the artifact upload**. openbuild collected **249 tests / 50
spec files** and reached 57 of them before the cap; at its current failure rate the suite needs
~3.5h. decidesk hit the identical cap twice at 45m16s/45m26s before a real verdict was obtained by
tightening timeouts in the STRICT direction (retries 1→0, per-test 30s→20s, `globalTimeout` inside
the job so Playwright exits with a tally rather than being killed).

🔑 **The cap lives in the SHARED workflow, not the repo** — a repo cannot fix it locally.

## 🔴🔥🔥🔥 `require-full-coverage: false` IS the silent-green switch — openregister proved it

openregister's `Hydra Gates` job was reporting **`success`** while **its own log said
`EXCEPT GATES 4 33, WHICH DID NOT RUN`.** The waiver does not fix the gap; it deletes the
assertion that would have told you about it.

Contradicting my own briefing: I claimed all 22 repos left `require-full-coverage` at its default
true. **False — openregister and openconnector both set it to `false`** and so already carried the
exact defect. openregister's is REMOVED. ⚠️ **openconnector's is STILL LIVE**
(openconnector#1152 open, unmerged) — and removing it turns that repo red on a genuine gap, so it
is a sequencing decision: land the fix first, then the waiver removal.

🔑 Same shape as the hermiq/openconnector pair: **identical real defect, opposite verdict, decided
entirely by a config flag.**

## ✅ THE PAYOFF — v1.3.0 turned a wall of noise into ONE real failure

Before (v1.0.1), typical repo: `COVERAGE: 58/61, DID NOT RUN: 4 24 33` — three unexplained gates,
indistinguishable from each other. After (v1.3.0): `58 of 63, 5 not-applicable, 58 of 58 applicable
RAN`.

The residue is **one genuine gap in exactly three repos**: `gate-24 integration-parity` in
**procest, hermiq, openconnector** — they DO register integration leaves but ship no
`scripts/check-integration-parity.sh`, so the gate inspects nothing and says *"subject matter is
UNVERIFIED by this run"*. Every other repo declares it NOT APPLICABLE correctly.

🔑🔥 **A gate that can say "not applicable" is worth more than one that can only say "pass".**
Without that vocabulary, a real gap and an irrelevant gate produce identical output.

## 🔴🔥🔥🔥 Variant 31 — a gate job that HAS NOT SPAWNED YET looks exactly like one that does not exist

`Hydra Gates` is gated behind the E2E job, so it is **absent from `gh pr checks` until E2E
finishes**. An agent read "all checks settled", merged opencatalogi #811 — and the gates job
materialised **~5 minutes later and landed RED**.

🔑🔥 **"All checks settled" is not a terminal state while a dependent tail can still spawn.** A job
that has not been created yet is indistinguishable from a job that will never exist, and both look
like "nothing to wait for". Before merging, check that every job the workflow DECLARES has actually
appeared — not merely that the ones present are green.

⚠️ Same repo family: pipelinq's Hydra Gates came back **CANCELLED** on a base run — no verdict —
while also being absent from the checks list until E2E completed. Two different non-verdicts
wearing the same "nothing red here" appearance.

✅ Note this is the fourth distinct way a gate verdict has been absent-but-invisible today:
missing job (deleted by an upstream failure), zero-job startup failure, cancelled at the 45-minute
cap, and now **not-yet-spawned**.

## 🔴🔥🔥 Variant 32 — a repo's OWN drift guard, wired only into a script NO workflow runs

launchpad ships `scripts/check-license-headers.sh` enforcing its own REQ-LIC-005. It was **failing
at baseline on 10 `src/` files** — and nothing ever surfaced it, because it is wired **only into
`composer check:strict`, which no workflow invokes.** A guard that exists, works, and is never
called. It now passes.

🔑 **Grep for checks that exist in `composer.json`/`package.json` scripts but appear in no
workflow.** A guard nobody runs is indistinguishable from no guard, and it is worse than absent
because its presence reassures.

## 🔴🔥 Why Hydra Gates was absent on some repos — the FIRST term of the guard

`if: inputs.enable-hydra-gates && !cancelled()`. When the input is false the **first** term deletes
the job entirely — it does not skip, it does not appear. ⚠️ `enable-hydra-gates` **defaults to
false**. So "no gates job in the run" has (at least) three distinct causes now: input false, an
upstream failure deleting it via `needs`, and **not yet spawned**. All three look identical.

## ⚠️🔥 npm 10 vs npm 11 disagree about OPTIONAL PEERS — a lock regenerated locally breaks CI

CI runs **npm 10.8.2** (shared `quality.yml` defaults `node-version: "20"`) while several repos
declare `engines: npm ^11.x`. Measured: `rollup-plugin-license` → `fdir@6.4.3` declares
`peerDependencies: { picomatch }` with `peerDependenciesMeta.picomatch.optional = true`.
**npm 11 elides it; npm 10 materialises it and demands a lock entry.**

🔑🔥 So `npm install --package-lock-only` on a modern local npm gives a **zero-line diff** — the lock
looks perfectly in sync — and then `npm ci` fails EUSAGE in CI. **Regenerate with
`npx npm@10.8.2`, and dry-run `npm ci` under BOTH majors.** Until `node-version` and `engines`
agree, any locally-regenerated lock re-breaks CI the same way.

## 🔴🔥🔥🔥 Variant 33 — a standing RELEASE PR makes every `development` PUSH run cancel itself

`concurrency: group: quality-${{ github.head_ref || github.ref_name }}` with
`cancel-in-progress: true`. Every repo has a long-lived **"Release: merge development into beta"**
PR whose `head_ref` is `development`. So a **push to development** and that **PR's event** render
the *identical* group, and the push run is killed — losing by about **9 seconds**.

**Consequence: every push-only job never runs.** openconnector's `Coverage Baseline Check` was
cancelled **4 out of 4** times. On the surviving PR run that job reports **`skipped`**, which is
correct for a PR event and **renders exactly like a pass**. Nobody ever sees it.

✅ Fixed in openconnector **#1158** (merged 21:31Z) by suffixing `-push` on the group for
`main`/`development` pushes only. Proof: openconnector's **first-ever completed `development` push
run** (31048998594) printed `Coverage baseline: 60.65% / current: 60.65% / unchanged`. Fleet sweep
of the other 15 dispatched.

⚠️ **A coverage baseline that is too LOW fails as hard as one too high** — the push job runs
`--update-baseline` and fails on a non-empty `git diff`. openconnector's said 60.64 where CI
measures 60.65.

## ✅✅ THE KEYSTONE LANDED — v1.5.0, measured on the SAME 22 trees per version

| gate | v1.3.0 | v1.4.0 | **v1.5.0** |
|---|---:|---:|---:|
| 46 spec-anchor-existence | 2,228 | 1,995 | **918** |
| 40 form-label-association | 1,211 | 1,211 | **517** |
| 9 semantic-auth | 45 | 45 | **11** |
| 7 no-admin-idor | 32 | 32 | **26** (partial) |

🔑 **Methodology worth copying:** each gate version was run against the *same* 22 trees using its own
code — **no CI output was read** — so a fleet split across versions could not skew the comparison.

### 🔑🔥 ROOT CAUSE of the `SCOPE WAS EMPTY` reporting bug I chased all night
It came from **`grep -q "0 changed file(s)"` — a SUBSTRING match**, so **`10 changed file(s)`
triggered it**. The epilogue contradicted its own header and manufactured doubt about healthy runs.
That single unanchored grep is why both of my discriminators failed.

### ⚠️🔥🔥 gate-28's NUL byte could produce a false **GREEN**, not just a false RED
Worse than filed: depending on the grep, a NUL byte yields a false RED **or a false GREEN in which
the file is never checked at all**. Verified: an `@license AGPL-3.0-or-later` **passing silently**.

### 🔴🔥 The `/tmp` collision, demonstrated end-to-end
Two concurrent runs at v1.4.0: **petstore reported "gate-46 FAIL — 26 unresolved targets" pointing
at a log that app-versions had truncated to 0 lines.** 🔑🔥 **Had the truncation landed before the
`wc -l`, petstore would have reported PASS over 26 REAL findings.** The package's own test suite had
the same bug (`test_gate_route_auth.sh`: 7 failures under the harness, 0 standalone).

### ✅ Mutation-checked BOTH ways — the standard to hold
Every relaxed predicate was mutated to always-true **and** always-false, and **each must fail**:
gate-7 tenancy 8/4 · gate-19 `_ref_is_live` 8 · gate-40 label 10 · gate-47 2/13 · gate-46
`has_anchor` 18. Suites: 25 helper (0 failed), 39 entry-point (0 failed).

⚠️ Its own first draft used `set +e`/`set -e`, **leaking errexit into the remaining 3,700 lines** and
aborting every scoped run — caught by the existing test suite. A test suite that catches the
test-writer is the point.

## 🔴🔥🔥🔥 THE FLOATING/PINNED SPLIT, ACUTE — `@main` calls scripts only the NEWEST TAG ships

`quality.yml@main` invokes `scripts/lib/check_spec_anchors.py`, `check_form_labels.py` and
`check_license_triangle.py` **by path**. Verified by recursive tree listing per ref:

| ref | scripts present |
|---|---|
| v1.0.1 · v1.2.0 · v1.3.0 · v1.4.0 | **0 of 3** |
| v1.5.0 · main | **3 of 3** |

Every one of the 16 apps pins v1.3.0 or v1.4.0 ⇒ **Hydra Gates fails `exit 1` fleet-wide**, and the
workflow's own output says *"This is NOT a code-quality finding about your repository."*

🔑🔥 This is the third distinct bite of the same split in one day (see the `require-full-coverage`
default change, and #168's by-path `axe-run.cjs`). **A floating caller that references the pinned
package BY PATH is an unversioned interface**, and every new file it calls is a fleet-wide outage
against every consumer that has not yet bumped. **Pin both halves from one tag, or float both.**

## ⚠️ Independent confirmation of the fleet gate breakage, with a timestamp

The same agent hit it live: `hydra-gates-ref: v1.3.0` no longer contains scripts the `@main`
workflow calls — **11 seconds, 0 gates, reported as `failure`** — while **the same config ran 58
gates 7 hours earlier.** So the breakage began when v1.5.0's scripts landed on `main`. 🔑 *"Same
config, same repo, different day"* is the cleanest possible proof that the cause is upstream.

## ✅ THE FIX FOR THE FLOATING/PINNED SPLIT: a PREFLIGHT that names it

`quality.yml@main` now checks, before running gates, that the pinned package actually contains the
files it is about to execute by path, and fails with:

```
::error::hydra-gates-ref '<REF>' does not contain:<MISSING>
::error::This workflow floats on @main and executes those paths by name inside the
         PINNED package, so a pin older than … cannot satisfy it.
```

plus a capability probe that reads the consumer's own accounting rather than parsing a version
(`hydra-gates @ v1.4.0 reports NOT APPLICABLE separately from SKIPPED — coverage enforcement can be
honoured`).

🔑🔥 **This is the right shape for any floating-caller/pinned-callee boundary**: assert the
capability you are about to use, name it in the error, and say explicitly that it is *not* a finding
about the consumer's code. Without it, a fleet-wide upstream desync arrives as 16 mysterious repo
failures. **Probe the CAPABILITY, never parse the version** — a pin may be a branch, a SHA, or a
fork.

⚠️ Verification note for the roll: the runs sampled immediately after a pin bump may **predate** it.
Check `createdAt` against the merge time before reading a post-bump verdict — otherwise the old
failure looks like the fix not working.

## The floating-caller / pinned-callee contract (2026-08-05/06)

`quality.yml` is consumed `@main` while `hydra-gates-ref` is PINNED per caller, so
every path the workflow executes inside the package is an UNVERSIONED INTERFACE.
It has now broken four ways:

- **#168** — a change on main made the workflow run `axe-run.cjs` BY PATH; every
  repo whose pin predated the file failed with a message naming neither.
- **#173** — flipping `require-full-coverage` to `default: true` on main reached
  v1.0.1 runners predating the coverage accounting ⇒ `exit 98`. 🔑🔥 a shared-side
  DEFAULT change is a fleet-wide behaviour change against every OLD pinned
  consumer. Probe the consumer's CAPABILITY, never parse a version (a pin may be
  a branch/SHA/fork), and WITHHOLD the flag it cannot honour.
- **v20** — all 22 repos pinned `v1.0.1`, predating the fixes ⇒ 16 gates DEAD
  fleet-wide (#159). 🔑🔥 a pinned ref is a SILENT expiry date on every upstream
  fix: pair a shared-workflow fix with a CONSUMER-REF SWEEP.
- **08-06** — swept 11 repos v1.3.0/v1.4.0 → **v1.5.0** (the first tag carrying
  `check_spec_anchors.py`, `check_form_labels.py`, `check_license_triangle.py`).
  Verified each path AT the tag rather than trusting "newest".

⚠️ Two gate defects filed from that sweep:
- **#178 gate-28 license-triangle** blocks every FRONTEND-ONLY PR in a PHP repo:
  scope comes from the DIFF, but "subject exists" is judged from the REPO, so a
  PR with no `lib/**.php` reports `structural` instead of NOT APPLICABLE.
- **#183 exit 99 on a mainline push** — the caller passes an EMPTY base and lets
  the package auto-detect; where the chain lands on the branch being pushed,
  base IS HEAD and v1.5.0 rightly refuses to "PASS over an empty file set".
  Depends on the repo: openregister (default `main`) exits 99 and gates NOTHING;
  hermiq (default `development`) runs and reports. 🔑 the refusal is correct —
  the caller is what puts the package in that position.

## ✅✅ THE PAYOFF — v1.5.0 now STATES ITS OWN LIMITS in the log

A scholiq PR run after the bump:

```
[hydra-gates] GATES THAT DID NOT RUN: 28
[hydra-gates] These gates skipped because a prerequisite was absent in this repo
[hydra-gates] (no manifest, no node_modules, no e2e suite, ...). They checked NOTHING.
[hydra-gates] WAIVERS: 129 file(s) carry an '@e2e exclude <reason>' tag.
[hydra-gates] Those waivers are honoured by gates 16/19/26. Each must carry a reason;
[hydra-gates] a green above is partly a statement that someone justified them, not that
[hydra-gates] the underlying coverage exists. Review them if the green matters.
[hydra-gates] RESULT: 1 GATE(S) FAILED. Exit code is the failure COUNT, not a boolean.
```

🔑🔥 **This is the antidote to the whole session's defect class.** A gate that reports how many gates
checked NOTHING, and that says its own green is partly a record of waivers rather than of coverage,
cannot produce the silent false-green that started this. **Make every aggregate check declare its
non-coverage alongside its result.**

## 🔴🔥🔥🔥 NONE of the e2e work can block a merge — 0 of 20 repos require it

**0 of 20 fleet repos require `E2E Tests (Playwright)` to pass before merging, and 17 of 20 have NO
branch protection on `development` at all.** The suites run, find real defects, and **cannot stop
anything**. Filed `.github#190`.

🔑🔥 **A gate's authority is a separate property from its correctness.** We spent the session making
checks honest; whether anything is *required* is a governance setting nobody had reviewed.

## ⚠️🔥 A `fix/**` branch gets NO CI ON PUSH AT ALL

`code-quality.yml`'s push trigger is `[main, development, feature/**, bugfix/**, hotfix/**]`.
**`fix/**` is not in it** — nor is `ci/**`, `chore/**`, or `test/**`. Only the PR event measured any
of tonight's work on such branches.

🔑 Branch-name conventions and CI triggers drift apart silently: the branch still pushes, nothing
runs, and the absence looks like "no problems found". Worth reconciling the trigger list against the
names people actually use.

## 🔴🔥🔥🔥 Variant 35 — a DEV-ONLY CVE silently DELETED the whole test tier, and I reported the result as GREEN

`CVE-2026-67434` (**php_codesniffer**, a dev-only code formatter with no runtime exposure) landed in
`roave/security-advisories`. The shared `quality.yml` gates the test tier on
**`needs.security.result != 'failure'`**, so a failing `Security (composer)` turns **E2E, PHPUnit
AND Newman to `skipped`**.

**A skipped job renders as a grey tick, not a red X.** Measured on nldesign: the 08:49Z baseline ran
**110 tests**; the 11:18Z run ran **zero** and looked fine.

🔴🔥 **I fell for it while documenting it.** I reported **procest as "fully green, 0 failures"**. Its
Security job had failed → E2E and Newman were **skipped** → skipped is not failure → my count read
**zero**. Its tests never ran. Same for **softwarecatalog**. openregister's green was real (Security,
E2E and Newman all genuinely succeeded).

🔑🔥 **Counting failures is not enough — count what RAN.** A per-repo "0 failures" must be read
alongside the skipped list, or the healthiest-looking repo is the one whose tests were deleted.
✅ The tell: `Security (composer)=failure` sitting beside `E2E=skipped`.

✅ Fix: one-line lockfile bump to `squizlabs/php_codesniffer` **3.13.6** (published 01:52Z the same
morning).

⚠️ **Design question raised, not decided**: gating the TEST tier on the SECURITY tier means any
advisory deletes all test evidence. A security failure should surely block a *merge* — should it
delete the *tests*? Third instance of `needs:` implying `success()` tonight: a failing
`Security (npm)` deleted app-versions' E2E job entirely, and a skipped producer deletes any
dependent gate.

## ⚠️ `roave/security-advisories` cuts BOTH ways

Earlier tonight the finding was that it was pinned **3–5 months stale fleet-wide** and refreshed to
`3c9ad688a` (2026-08-01). Hours later a **fresh** advisory in that same feed deleted the fleet's
test tiers. 🔑 **A security feed that is current is a live input to your CI's control flow** — it can
change a build's behaviour with no commit on your side. Treat "the advisory database updated" as a
possible cause when a fleet-wide verdict changes overnight with no diff.

## 🔴🔥 Variant 36 — a GITHUB PLATFORM OUTAGE is indistinguishable from a code failure

pipelinq's `PHP Quality (phpstan)` and `Vue Quality (stylelint)` both showed **failure**. Neither is
a code defect:

```
Failed to resolve action download info. Error: Service Unavailable
Failed to resolve action download info. Error: Bad Gateway
##[error]Internal Server Error
```

GitHub could not download a composite action. The job reports `conclusion: failure` exactly as a
real lint error would, and a fleet sweep that counts failing job names records it as debt.

✅ **Discriminator:** `grep -c "Failed to resolve action download info"` in the job log. Verified
across the other 12 failing jobs in the fleet — **all returned 0**, so every other failure is
genuine. pipelinq's real count is **1** (Hydra Gates), not 3.

🔑 **Before attributing a red to the code, check it ran at all.** This joins the list of things that
look like a verdict and are not: 0 jobs (startup failure) · cancelled at the 45-min cap ·
concurrency-cancelled ~9s in · skipped by a `needs:` chain · queued but unfinished · and now
**platform outage**. Six distinct non-verdicts, all rendering as red or grey.

## 🔴🔥🔥🔥 Variant 38 — a DEPENDENCY raised its floor and 3 repos began testing an IMPOSSIBLE configuration

openregister set `<nextcloud min-version="32">` (`8d5181f7a`, #2378, *"where the ContextChat
interfaces exist"*) — **a correct raise**. Every leaf app still testing `stable31` then ran against
an instance where openregister **cannot install**, so every `/apps/openregister/...` call returned
Nextcloud's **HTML 404 page**.

🔑🔥 **Proven externally, not inferred:** the same **unchanged commit** passed at **08:05** and failed
at **08:35** — zero code change between. Re-running `development`'s own Newman on yesterday's commits
gave **decidesk 93 → 191** failures and **larpingapp 10 → 22**. docudesk was immune *only* because it
tests `stable32` only.

✅ **The rule:** an app's `min-version` must be **≥ the maximum floor of every `<app>` dependency it
declares**, and its CI matrix must not include a version below that floor. Removing `stable31` there
is **deleting an impossible configuration, not reducing coverage**. Precedent: openconnector#1173,
where it declared `min-version="28"` while its own openregister dependency required 32 — **the app
store advertised a range it could not deliver.**

⚠️ Sibling bug in the same family: **larpingapp and decidesk list `stable31` FIRST** in
`nextcloud-test-refs`, so a designated leg runs against the wrong version. doriath already reordered
for exactly this.

🔑 Generalise: **a shared dependency's version floor is a fleet-wide CI input.** When it moves,
every consumer's matrix silently becomes partly fictional, and the failures land in the consumers —
which is where nobody looks for the cause.

## 2026-08-08 — variant 39: a checker that EXISTS but has ZERO CALLERS (doriath, 20,433 hidden)

`doriath/tests/l10n/check-l10n-parity.js` is present in the tree and correct. It has **never been
invoked**: `git log -S 'check-l10n-parity'` shows the string has never appeared in `check-l10n.js`
on **any** branch. larpingapp's copy of the same pair differs by exactly the three lines that
`require` it.

Consequence: **`Frontend Check (test:l10n)` is GREEN on doriath because the parity half never runs.**
Executed by hand it reports **20,433 missing translations** (nl 413; each of 35 other locales 572 of
907) — roughly **22× larpingapp's volume**, in a secrets-vault UI.

🔑🔥 **A file's presence is not evidence it executes.** The repo-diff tell was cheap and decisive:
*two sibling repos ship the same checker; one wires it, one doesn't.* When a shared script exists in
N repos, diff the CALLER, not the script.

⚠️ Correctly **not** wired up on the spot — flipping a green job permanently red over 20k findings is
a product decision. Filed **doriath#180** with four options (recommended: env-var locale allowlist +
ratcheting). The blind-gate move would have been *deleting the file*; the reckless move would have
been wiring it silently.

### The "zero callers" shape now has THREE recorded outcomes, and the finding alone predicts none

| repo | orphan | right answer | why |
|---|---|---|---|
| softwarecatalog | a second publish path | **DELETE** | it was the *weaker* seam, with **no IDOR guard** — wiring it would have added an unguarded write |
| doriath | `check-l10n-parity.js` | **WIRE** (gated) | it hides 20,433 real findings |
| larpingapp | `EventRoster` in `registry.js`, absent from `manifest.json` | **WIRE** | the check-in surface is unreachable; a spec task was ticked for it and 8 newly-translated strings render nowhere |

🔑 **Always trace the SIBLING seam before choosing.** Two opposite fixes, same finding text.

## 2026-08-08 — variant 40: a PR BASED ON A FEATURE BRANCH is gated by NOTHING

launchpad **#53** (suppression adjudication, **67 files**) had **never been tested once**. Its base
was another feature branch, and `code-quality.yml` triggers only on PRs into
`main`/`beta`/`development`. So no workflow ever fired.

🔑🔥 **`gh pr checks` reported "no checks reported"** — which reads like *pending*, not like *this
change has never been gated*. Retargeting the PR to `development` gave a 67-file change CI **for the
first time**. ✅ Merged as `0f83688b` after it actually ran.

⚠️ Interacts with the strict-subset merge rule: **a PR with no checks has no failure set**, so it is
not "mergeable by subset" — it is **unmeasured**. Absence of a failure list is not a short one.
🔑 **When a PR shows no checks, read its BASE REF before concluding CI is slow.**

## 2026-08-08 — 🔑🔥 A DEP BUMP VERIFIED ON THE WRONG TOOLCHAIN IS NOT VERIFIED

doriath's `npm ci` **and** a full `npm run build` **and** the docs build all **succeeded locally** —
on **npm 11.13.0**, while `package.json` declares **`^10.0.0`**. On CI the same PR fails
`EUSAGE … Missing: vite@8.2.1, esbuild@0.28.1` (+56). **It nearly reported the opposite result.**

🔑 Isolated properly, one variable at a time, npm pinned to CI's **10.8.2**: PR root → **exit 1** ·
development root → **exit 0** (1561 pkgs) · PR docs → **exit 0** (1388 pkgs). ✅ Took only the docs
half into #183; all 9 npm checks that fail on #175 pass there.

⚠️ #175 also hid, under 8 legitimate CVE bumps, **a root lockfile that removed 58 packages, added
none, and bumped nothing.** Sixth PR today whose diff contradicts its framing.
⚠️ A sibling PR failed with **`ERESOLVE`, not `EUSAGE`** — `@nextcloud/eslint-config@9` needs
`eslint>=10`, `@conduction/nextcloud-vue@2.2.0-vue3.3` declares `peerOptional eslint "^8.56.0 || ^9.0.0"`.
**Unfixable inside the consuming repo.**

## 2026-08-08 — 3 repos are PINNED at gates v1.3.0, so gate-46 CANNOT RUN there — and the pin was RIGHT when written

Swept all 21 repos for `hydra-gates-ref`. **The 16 apps + hermiq + zaakafhandelapp are unpinned
(float `@main`) — correct.** Three are pinned at **v1.3.0**: **planix, petstore,
nextcloud-app-template.**

⚠️ **v1.3.0 predates `check_spec_anchors.py`, so gate-46 never runs in those three** — the job says so
itself and prints *"This is NOT a code-quality finding about your repository."* **petstore's measured
23 → 0 is invisible to its own pipeline.** So every fleet gate-46 total excludes at least three repos.

🔑🔥 **The pin is documented and was CORRECT when written** — and reading the comment before touching
it is the point. It records that the *previous* pin (v1.0.1) was worse in two measured ways:
1. **STALE** — it predated #147/#148/#149, so *"16 gates reported PASS when their helper never ran"*.
2. **RED** — `quality.yml` floats `@main` while the package is pinned, so #164 flipping
   `require-full-coverage` to default TRUE made every pin older than `f7eaf2a` **fail the coverage
   assertion for gates it has no subject matter for**: `v1.0.1 exit 98 "GATES THAT DID NOT RUN: 24 33"`
   vs `v1.3.0 exit 0`.

🔑 **So a pin fixed a real, measured breakage — and acquired a new failure mode by standing still.**
*"A later gate change cannot move this repo's verdict without a commit here"* is exactly the property
that now means **new gates never apply**. For the **template repo new apps are scaffolded from**, that
is backwards: it should be the *first* to meet a new standard, not exempt.

⚠️ **Do not unpin blind.** The original failure was the coverage assertion. Today's #256/#258/#261/#262
changed that accounting substantially — **re-measure unpinned before removing the pin**, and if it
passes, delete the pin *and* the comment's now-obsolete rationale together.

## 2026-08-08 — RULE: repos NEVER pin the gates, always track newest (Ruben)

> *"repo's should not pin gates but always use newest"*

Swept all 21 repos: the 16 apps + hermiq + zaakafhandelapp already float `@main`. Only **planix,
petstore, nextcloud-app-template** were pinned at **v1.3.0** — and that pin made **gate-46 physically
unrunnable** there (it predates `check_spec_anchors.py`), so petstore's real 23 findings were invisible
to its own pipeline.

⚠️🔑 **All three unpin PRs ALREADY EXISTED, opened 2026-08-06, none merged**: nextcloud-app-template
#132, petstore #34, planix #322. **Two days unlanded, and in the meantime the pin hid 23 findings and
skewed every fleet gate-46 total.** That is the *fourth* time today an unlanded-but-ready PR cost real
work — after larpingapp#273 (redone from scratch), procest#749 (an empty squash that produced a
vacuous green), and the 12 sniff PRs.

✅ planix#322 merged (strict subset). ⚠️ #132 and #34 both failed `check:manifest`, which
`development` does not — but their CI last ran on **08-06**, before today's ~21 gate merges **and**
before the v1/v2 manifest-validator fix (template#136, petstore#44). **Refreshed the branches rather
than judging on two-day-old runs.** ⚠️ petstore **#35 is a deliberate "rollback rehearsal — DO NOT
MERGE"** proving an explicit pin is still honoured; left alone.

🔑 **The pin's own rationale was sound and still expired.** It read: *"tagged so the ref stays
reproducible and a later gate change cannot move this repo's verdict without a commit here."* That is
the same property as **"a new gate never applies to this repo"** — and for the scaffold template,
*a gate missing here is missing in every app generated from it*. **Reproducibility of a verdict and
currency of the standard are in direct tension; this fleet chooses currency.**

⚠️ My own slip while doing it: I wrote `set -e` then a pipeline of `gh api` calls and **echoed
"committed" unconditionally** — both API calls failed (422 branch exists, 409 sha mismatch) and my
script reported success. **Caught only because I grepped the branch afterwards and found the pin still
there.** Same shape as every exit-code trap today, committed by me, in the act of recording them.

## 2026-08-08 — 🔴 FOUR pipelines on `main` that have never produced a verdict

1. **opencatalogi's `Code Quality` has NEVER STARTED on `main`** — **7 of 7 runs are `startup_failure`
   with ZERO jobs, since 2026-05-08.** Cause: the caller grants workflow-level
   `permissions: contents: read, packages: read` while the shared `quality.yml` requests
   `contents: write` + `actions: write`; **GitHub rejects the reusable-workflow call at startup.**
   🔑🔥🔥 **A `startup_failure` has ZERO jobs, so it is INVISIBLE to every "which jobs failed" query** —
   including every baseline I took today. Three months dead. **Fleet sweep: opencatalogi/main is the
   only one.**
2. **nldesign's entire PHP suite on `main` dies at `composer install`** — it has never analysed code.
3. **doriath's push-triggered `Code Quality` on main reports PHPUnit/Newman as `skipped`, with the job
   name still showing the unexpanded `${{ matrix… }}` template** — the matrix never expands on push,
   so mainline pushes give **no** PHPUnit verdict. launchpad's push run has no PHPUnit job at all.
   Manual dispatch shows PHPUnit **red on all 4 legs** on both.
4. **decidesk's `main` had no `Code Quality` run between 2026-05-12 and today.** PHPUnit passed in May
   and fails on all 4 legs now; **nothing reported the regression.**

## 🔑🔥🔥 2026-08-10 — A WHOLE-JOB DEATH IS NOT A "NAMED REFUSAL"

Removing `hydra-gates: needs: [playwright]` looked safe: that edge only carried
the axe report, and **zero of 20 consumers set `enable-axe`**. But the refusal
step sat **before the checkout**, so with `enable-axe: true` the job emitted
**0 `[gate-*]` lines — gate-33 produced no verdict AND NEITHER DID THE OTHER 63.**
✅ Withdrawn; the edge is restored (62 gate lines, `PLAYWRIGHT_RESULT: skipped`
resolves, job fails **at the end** with a named reason).

🔑 The principle was already written on the `axe-check` step and worth quoting:
***"a gate that suppresses sixty other gates to report itself is its own kind of
outage."*** **A refusal must be a `_skip` with a reason, inside the run — not a
job that dies before producing any verdict.**

⚠️🔥 **The measurement trap that hid it, twice in one task**: `.github` sets
`enable-axe: false` and has **no `package.json`**, so every green run was over a
**branch never entered**. The same shape hid an unescaped-backtick bug that
would have **executed `npm ci` in the exact branch where the install must be
skipped**. 🔑 ***A green run over an unentered branch is not evidence about that
branch*** — set the input and look.

⚠️ **`needs:` cannot be conditional.** Making one job's edge depend on an input
requires two mutually exclusive jobs (~120 duplicated lines of a
security-critical runner) — the real prerequisite is a **composite action**.
⚠️ And a bare **`./` path in a reusable workflow resolves against the CALLER's
checkout**, not the workflow's repo — reference it as
`ConductionNL/.github/.github/actions/<name>@main`.

⚠️ Honest sizing after the withdrawal: dropping **`php-quality`** alone (it
gated nothing, per #194) moves the gates verdict **~t+7m → ~t+4.8m**. ⚠️ And a
`Package invariants` red was **cancelled by the agent's own pushes, not failed**
— cancelled is still no verdict.

## ⚠️ Three ways a "failure" is not a verdict about the code

All three seen on 2026-08-10:
1. **`cancelled`** — no verdict at all. `gh pr checks` renders it as *"fail"*.
   hermiq had **7 consecutive cancelled push runs**; its concurrency group
   collided with the standing dev→beta PR (whose `head_ref` IS `development`).
   After the `-push`/event suffix fix, the very next push run completed — the
   first verdict that repo had ever produced on its own branch.
2. **Infrastructure** — larpingapp's Newman "failure" was
   `curl error 60: SSL certificate problem: self-signed certificate` during a
   composer download. I nearly attributed it to a gate merge. **Read the error
   before attributing the failure.**
3. **A dispatch cancelling a push on the same ref** — firing
   `workflow_dispatch` ~10s after a merge cancels the push run. I did this to
   softwarecatalog and then reported it as "no verdict"; the cause was me.

🔑🔥 The shared shape, and the same one as the harness that silently skipped a
stage: **an instrument that cannot distinguish "did not happen" from "happened
and was fine."**

## 🔥🔥🔥 gate-33 axe-core COULD NEVER HAVE RUN — in ANY repo. Fixed in .github#338

2026-08-11. The shared workflow invokes the axe runner **by absolute path** from
`${GITHUB_WORKSPACE}/gates/`, while the packages install into
`server/apps/<app>/node_modules`. CommonJS resolves a module's `require` calls
from the **entry file's directory upward** — and `gates/` is a **sibling** of
`server/`, so the walk never enters the app tree. Result:
`Error: Cannot find module '@playwright/test'`.

🔑🔥 **All 11 other callers with an `enable-axe` line set it to FALSE**, so
docudesk was **the first repo ever to exercise this path** — the gate had been
broken since it shipped and nothing could reveal it.

⚠️🔥 **THE CONTROL PASSED FOR THE WRONG REASON — third instance of this exact
shape.** The step directly above printed `@axe-core/playwright resolved.` on the
same red run, using **`node -e`**, which resolves from the **step's cwd**. It
measured *whether the package was on disk*, never *whether the RUNNER could reach
it*. Same family as `node -e "require('ajv')"` resolving **upward** into an
inherited `node_modules` → see [[controls-that-pass-for-the-wrong-reason]].
🔑 **A resolution probe must resolve the way the CONSUMER does** — the fix
rewrote it via `createRequire` **anchored on the runner**, so it now fails exactly
when the runner would.

✅ Proven both directions on the **shipped** `axe-run.cjs`: no `NODE_PATH` →
`MODULE_NOT_FOUND`; with it → past resolution into the runner's own validation.
Then in real CI: `axe self-test OK: rule=button-name impact=critical nodes=1` and
a **scope control** (inside probe reported, outside probe not). **The zero is a
measured zero, not an empty pass.**
Result: docudesk `[gate-33] PASS`, `ALL 25 APPLICABLE GATES PASSED — and all 25
of them ran`.

⚠️ The exemption's stated reason ("core's own violations that DOM scoping does
not remove") was **DOUBLY expired** — upstream scoping exists *and* the app's DOM
has zero violations. See [[an-exemptions-reason-is-a-testable-claim]].

⚠️ Watch: docudesk gate-23 reports **WARN/PASS today but will FAIL once the
bake-in epoch passes** (`ApprovalStepListener` should consume OR's
`ApprovalService`). 🔑 A gate in WARN mode is **debt with a due date**.

## ✅ FLEET SCAN CLEAN: the stable31 defect was zaakafhandelapp-only

Scanned `development`/`main`/`beta` across 14 repos for the real combination —
*(Newman or Playwright enabled) AND `nextcloud-test-refs` unset*:
- **`development`: ZERO.** All 11 core apps set it; zaakafhandelapp was the only
  one, now fixed.
- **`beta`: 3 hits (openconnector, launchpad, pipelinq) — but DORMANT.** Their
  `on:` blocks list `push: [main, development, feature/**, …]` (**no beta**), and
  a `development → beta` PR runs the **head's** workflow, which has refs set.
  They also still reference the old `Conduction/.github` org — stale content no
  trigger reaches. **Not a live false-green.**
🔑🔥 **The scan checked whether the config CAN EXECUTE rather than reporting the
first hit.** A grep hit in an unreachable file is not a finding.
⚠️ Positive control mattered: the first pass had no `?ref=` and read the stale
`main`, reporting zaakafhandelapp UNSET **after it had been fixed**.
⚠️ Related: **`main` across the fleet is materially behind `development`** — most
repos have `enable-newman`/`enable-playwright` **entirely absent** there, so
**main-branch pushes run a much weaker gate set.**

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (16)

- [[codeberg-actions-stuck-reusable-uses]]: Org-wide Codeberg CI hangs — reusable-workflow https:// uses form yields empty runner label; fix = short uses form + pre-merge runs-on docker→codeberg-small
- [[a-check-not-listed-in-frontend-checks-runs-nowhere]]: hermiq's companion bundle-budget guard was written, committed and never added to `frontend-checks:` in code-quality.yml, so its budget was blown by 33% with every gate green.
- [[badges-filter-event-push-so-a-sweep-is-invisible]]: Every app-health badge filters event=push, so workflow_dispatch runs (the Friday drift sweep) cannot turn any badge red — dispatching is not reporting.
- [[caller-permissions-ceiling-kills-reusable-workflow]]: A `permissions:` block on a workflow that CALLS a reusable workflow is a ceiling, not a request — too narrow and the run dies at startup with ZERO jobs, so the PR reads as green.
- [[fleet-ci-dead-two-months-wrong-org-ref]]: 8 fleet repos call reusable workflows from the nonexistent org `Conduction/.github` — every Code Quality run produced ZERO jobs and failed instantly for two months
- [[forgejo-php-container-needs-node]]: Forgejo PHP CI jobs in php:8.3-cli container fail exit-127 because actions/checkout needs node
- [[hydra-diff-check-needs-dotgithub-clone-beside-it]]: hydra's diff-check runs the gates from the ConductionNL/.github hydra-gates package and expects a clone at hydra/../.github; without it the gates step crashes or checks nothing and the diff check looks green
- [[hydra-gate-runner-set-u-abort-reads-as-green]]: run-hydra-gates.sh died at gate-49 under set -u on an unset HYDRA_GATE_PR_BODY — and an abort before the summary is indistinguishable from a green run
- [[making-a-hydra-gate-advisory-must-update-the-package-invariants-allowlist]]: The ConductionNL/.github 'Package invariants' test holds a list of gates allowed to be advisory-only, so switching a gate to warning without adding it to that list reds every .github PR.
- [[needs-implies-success-and-empty-artifact-passes]]: Two ways wiring a producer to a consumer creates a dead gate: GitHub Actions `needs:` implies success() so the dependent job VANISHES when the producer skips; and a validator that returns PASS on an empty `{}` artifact converts a loud SKIP into a silent false pass.
- [[or-playwright-gate-now-live]]: openregister's Playwright E2E job is enabled and GREEN as of 2026-08-02 — from a small tests/e2e/ci set, not the 58-spec root suite
- [[oversized-run-step-makes-workflow-unresolvable]]: A SINGLE `run:` step over ~19-21 KB makes a reusable GitHub workflow UNRESOLVABLE — the run reports jobs==0, not a failure. Not file size, not input count. Bracketed: 18,965 B resolves, 21,109 B does not.
- [[playwright-test-path-inert-without-its-own-config]]: The shared quality workflow's playwright-test-path input does nothing unless a playwright.config.ts exists AT that path — it silently falls back to the repo-root config and runs the whole tree.
- [[second-live-ci-on-codeberg-invisible-to-github]]: Codeberg is RETIRED (2026-08-04) — GitHub is the only forge; but ~81 .forgejo workflows still sit in 12 app repos as residue and still ran (mostly red) right up to the cutover
- [[shared-e2e-job-never-succeeded-and-irepairstep-rbac]]: The shared quality workflow's E2E Tests (Playwright) job has never recorded a single success anywhere in the fleet. ⚠️ CORRECTED 2026-08-02: the IRepairStep-RBAC half of this memory was WRONG — sessionless seeding works via saveObject(_rbac: false)
- [[sibling-app-install-before-setup-php-runs-on-the-runner-image-php]]: In the shared quality.yml the PHPUnit job installed sibling apps before Setup PHP, so composer ran on the runner image's own PHP (ext-redis 5.3.7) and integriq's lock (symfony/cache 7.4 needs ext-redis >= 6.1) killed every PHPUnit cell in 9+ apps before a single test ran.

<!-- MEMBERS:END -->
