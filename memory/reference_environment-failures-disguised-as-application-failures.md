---
name: environment-failures-disguised-as-application-failures
description: Four fleet-wide defects found 2026-08-11 where a broken environment or gate reported itself as broken application code
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T12:53:05.873Z
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---

2026-08-11 fleet sweep, 11 agents. Four separate defects share one shape: **the
harness failed, and the failure was reported in the vocabulary of application
bugs.** Each one, followed naively, leads you to change correct code.

## 1. 🔴 `occ app:enable` FAILS and is swallowed as a `::warning::`

**Applies to:** every repo using `additional-apps:` in `ConductionNL/.github`
quality.yml. The step is:
```
php occ app:enable "$name" || echo "::warning::Failed to enable $name, continuing..."
```
The run **continues**, and the absent app resurfaces as ordinary test errors —
`Interface "OCA\OpenRegister\Service\Flow\IFlowNodeLogActions" not found`,
`Call to undefined method MockObject_ToolRegistryFacade::describeTools()`.

**Confirmed by** hermiq run `31490144919`: perfect **6/6 correlation** between
`grep -c 'Failed to enable openregister'` and each cell's error count —
`enable-failed=0 → Errors: 5`, `enable-failed=1 → Errors: 12`.

Two causes, both live:
- **deterministic** — OpenRegister's `appinfo/info.xml` declares
  `min-version="32"`, so **every `stable31` matrix cell fails**. A fleet config
  error: apps list stable31 while requiring an app that cannot install there.
- **transient** — `curl error 60 ... self-signed certificate` during composer
  install → Twig missing → `Class "Twig\Extension\AbstractExtension" not found`
  → enable crashed.

🔑 **A matrix cell that differs from its neighbours by PHP version alone is a
RACE, not a version rule.** Before touching app code for a red PHPUnit cell,
`grep -c 'Failed to enable'` the red cell's log against a green one's.

⚠️ I asserted hermiq's six cells failed *identically*, and used that to rule OUT
the `class_exists()` autoload family. **Wrong — I had read one cell of the
push-scope run.** Three of six carry 12 errors and no failure.

## 2. 🔴 gate-61 is DEAD on every `--full` run

`bin/hydra-gates` never forwards `--base` on `--full`, so the runner keeps its
hardcoded `origin/development`, gate-61 passes it to the checker unconditionally
→ empty diff → exit 3 → `NOT APPLICABLE`, **which does not count against
coverage**. Log even prints `Base ref: n/a — --full requested` immediately above
`gate-61 NOT APPLICABLE — the diff ... put every post-event registration out of
scope`. **There was no diff.**

Positive control, same tree, only the scope flag changed:
`check_listener_placement.py . --all` → **45 registrations checked, 3 failures.
0 of 45 were inspected on the run that said NOT APPLICABLE.**

🔑 **A `NOT APPLICABLE` whose stated reason names a DIFF is suspect on a
full-scope run.** Filed `.github#347` (fix) + `#348` (it also bundles a false
claim with a true one in one finding, so refuting the false half discards the
real defect). Real defect it was hiding: `openregister#2420`.

## 3. 🔴 `axe-run.cjs` reports every route after the first as 404 on a hash-routed SPA

It reads a null `page.goto()` response as **HTTP 0** and hard-dies; a
fragment-only navigation returns null. **Proven both ways with the same route** —
listed first it analysed at HTTP 200, listed second it killed the run and wrote
no report. `.github#351`.

⚠️ **The wording is the trap**: the error blames YOUR config, so the natural
response is to delete routes until it goes green — quietly narrowing
accessibility coverage to the landing page **while looking like a fix.**

## 4. 🔴 The `.github` checkout next to the app is NOT the gate package CI runs

openconnector's adjacent copy was **9 commits behind**, its checker **622 lines
against the canonical 1735**, and it produced **343 instead of the real 349**
(and 213 against `origin/beta`). An agent nearly filed a fleet-wide finding
claiming `.github#209` was only half-fixed, built entirely on that stale copy.

🔑 **If a locally-reproduced gate number disagrees with CI, suspect your checkout
before you suspect the gate.**

## Related, same session

- **gate-7 false-positive class** — `_GUARD_HELPER_NAME_RE` requires the auth
  token to be the **final** CamelCase segment, so verb-object predicates
  (`canUserAccessAgent()`) are not recognised as guards. Also, a 404-style
  tenancy refusal split across helper and caller is seen by neither regex.
  Verified fix takes hermiq **3 → 0** with all **86** gate-7 unit tests passing.
- **An invalid plant that does not fire is NOT evidence of a blind gate** —
  gate-7 enumerates via `git ls-files`, so an **untracked** plant is invisible;
  a gate-57 plant in `lib/Controller` was never scanned. See
  [[dead-gates]].
- ⚠️ **The MCP browser pool and the scratchpad are SHARED between agents** —
  browser-1 answered a request from another agent's page **on a different port**.
- ⚠️ **`npm install` during a Playwright run kills it** — bare exit 144, empty log.
- ⚠️ **A `git worktree` of a SUBMODULE aims writes at the PARENT checkout**
  (`--show-toplevel` returned `.git/modules/openregister`; `git status` showed
  6802 deletions). `git add -A` or `git clean` there hits the main checkout.

See also [[gh-run-list-branch-returns-any-workflow]] and
[[an-exemptions-reason-is-a-testable-claim]] — an exemption reason and
a `NOT APPLICABLE` reason are the same kind of claim: testable, and rotting.
