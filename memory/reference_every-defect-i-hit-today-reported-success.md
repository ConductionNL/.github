---
name: every-defect-i-hit-today-reported-success
description: "Six defects in one dossiq session, none of which raised; each was found only by running the thing against real data"
metadata:
  node_type: memory
  type: project
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-10T11:10:07.916Z
  hub: hub_ci-probe-design
  visibility: public
---

Six defects in one session on the dossiq task migration. **Not one of them
raised an error.** Every single one reported success, and every single one
was found by running the thing against real data rather than by reading the
suite.

1. **`_rbac`/`_multitenancy` are POSITIONAL parameters of
   `ObjectService::findAll()`, not config keys.** Passed inside the array they
   are silently ignored. `occ` has no session, so the read ran as Anonymous
   and the command printed "Read 0 task(s)" against an instance holding 34.
   Signature: `findAll(array $config, bool $_rbac = true, bool $_multitenancy = true)`.
2. **`findAll` returns RENDERED ENTITIES, not arrays.** My filter was
   `is_array($row)`, so every row was dropped. Same symptom: a clean run over
   zero rows, indistinguishable from success on an empty instance.
3. **`TaskBuilder` reads `key`, not `taskKey`.** The wrong name is discarded
   in silence, so my idempotency key was never persisted and a second run
   doubled 33 rows into 66.
4. **A docblock claimed idempotency the code never had.** I wrote the claim
   and did not implement it. Only re-running the command found it.
5. **A unit-test fixture encoded my own wrong assumption.** `statusType`
   carries `name`; `caseType` carries `title`. My fixture used `title` for
   both, so the test passed against a component that only read `title`, and
   the status badge was silently missing in the browser.
6. **A test that could not fail.** OpenRegister is not autoloadable in
   dossiq's unit runtime, so `class_exists` is always false and every
   assertion on `mirrorCreate()` returned before reaching the code under
   test. Rethrowing the engine failure left the suite green. Fixed by making
   `resolveService()` protected and overriding it.

**The habit that caught all six:** run the real thing, then mutation-check
the guard. Five mutations across the session each reddened exactly one test
and only that one; the sixth reddened nothing, which is how #6 was found.

**The corollary for gates.** A local `run-hydra-gates.sh` missing its
`/home/rubenlinde/lib` reported 18 SKIPPED (wiring) and 2 PASS out of ~93.
The real runner is at `../.github/hydra-gates/scripts/run-hydra-gates.sh` and
needs `--base <sha>` for the diff-scoped gates. See [[hub_ci-lies]].

Related: [[a-name-match-between-schemas-is-not-a-duplicate]].
