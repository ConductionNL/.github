---
name: a-red-e2e-job-that-never-started-playwright
description: "four consecutive decidiq development push runs showed E2E failure, but the first three never started Playwright at all, and the fourth revealed a spec polluted by an earlier spec's example-set import"
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-09-05T15:55:13.755Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

decidiq's E2E job was red on four consecutive `development` push runs. It looked
like one ongoing failure. It was **two completely different things**, and
treating "E2E=failure" as one signal would have hidden both.

## Telling "failed" from "never ran"

```bash
grep -ac 'Running .* tests using' "$log"   # 0 = Playwright never started
```

| run | that count | what actually happened |
|---|---|---|
| 4e1c0dd8, 1f1024de, a031faf9 | **0** | died in setup; job ~6 min; log ends at "Terminate orphan process" |
| 6eca4ec7 | 1 (`Running 252 tests`) | ran 35.9 min: **204 passed, 1 failed** |

🔑 A job that dies in setup produces **no tally, no `✘` lines, and no spec
names** — `grep '✘'` returns nothing, which reads exactly like "no failures".
The duration is the cheap tell: 6 minutes versus 36.

So merges that *fixed* the setup looked like they changed nothing, and the first
genuine E2E signal in weeks arrived looking like "still failing". See
[[collecting-a-spec-is-not-running-it]] and [[seed-required-slug]] for the same shape.

## The real failure underneath: one spec imported an example set

```
Goals: index lists all five seeded goals
  strict mode violation: getByText('Digitale dienstverlening leden',
  { exact: true }) resolved to 2 elements
```

A **duplicate**, not a missing row. Ruled out before acting, each with evidence
from the job log rather than reasoning:

- seed ran twice → its own log names **five** goal ids, one per title
- an example set loaded at seed time → `example_profile=none -> HTTP 200`
- the page renders every title twice → only **one** of five titles duplicated

Cause: `example-set-setup-step.spec.ts` (test #131) proves a multi-set pick
lands by genuinely **importing** the `works-council` and `association` sets into
the shared instance. `association.json` ships exactly one Goal, whose title is
verbatim one of `ci-seed.sh`'s — the fixture copies the profiles on purpose so
they cannot drift. `goals-pages.spec.ts` is test #145.

🔴 **A spec that imports a dataset is a spec that mutates every later spec's
world.** Playwright runs `workers: 1`, `fullyParallel: false` here, so file
order (alphabetical) decides who sees the pollution: `e` before `g`. The
duplicated title is the ONLY one the imported set carries, which is the
fingerprint that identifies the polluter.

The fix was `.first()` plus a comment saying why, because two goals may share a
title and the test's claim is "this seeded goal is listed", not "it is unique".
Weakening an assertion needs that argument written down or it reads as silencing
a failure — [[hub_tests-that-cannot-fail]].
