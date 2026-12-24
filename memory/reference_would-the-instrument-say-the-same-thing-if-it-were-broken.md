---
name: would-the-instrument-say-the-same-thing-if-it-were-broken
description: The test for whether a green result is evidence — five instruments in one session reported success while unable to observe the thing being claimed
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-24T21:00:56.067Z
  hub: hub_ci-probe-design
  visibility: public
---

🔴🔥 **AN INSTRUMENT THAT RAN AND REPORTED IS NOT EVIDENCE. ASK: WHAT WOULD IT HAVE SAID IF THE THING WERE BROKEN IN THE WAY I'M WORRIED ABOUT? IF THE ANSWER IS "THE SAME THING", IT ISN'T EVIDENCE.**

Sharper than "check which instrument can observe the claim", because in every case below an instrument *did* run and *did* report — it just wasn't answering the question asked. 2026-08-24, ADR-099 work, five in one session across two sessions collaborating.

## The five

1. **`git push -q … && echo pushed`** — push rejected non-fast-forward, `echo pushed` fired anyway. Reported the OPPOSITE of what happened. Worse: the `-q` was added to quiet dependabot noise, so *the tidying that made the signal cleaner is what disconnected it from the fact*. Same shape as a peer's import wrapper printing `ok` 46× over 404s (`'?' == '?'`).

2. **`grep -n "isset($this->organisationService)"`** in DOUBLE quotes — the shell expanded `$this` to empty, grep searched for `isset(->organisationService)`, found nothing. I read "no match" as "the fix is already merged" for a full minute. **Single-quote any grep pattern containing `$`.**

3. **A validator nothing calls.** `TriggerScheduleNode::validateConfig()` refused a missing cron since it was written; `FlowNodePreflight` only invokes it for STEPS (`$edge['config']`), and a trigger is not a step. Unit tests passed throughout *because they call the validator directly*. Only an e2e POST found it: `config:{}` → HTTP 201. That is why all 3 live schedule flows carried `config:[]`.

4. **`@method` tags in the FILE docblock, not the CLASS docblock.** PHPStan can't attach them → 40 "call to undefined method" across 4 files. **PHPCS and Psalm were clean the whole time.** One tool could see it; two could not.

5. **`E2E Org` has an EMPTY `authorization` config** while 5 sibling orgs have one. A narrowing assertion written in the obvious place goes green *because nothing is enforced*. Would have "proven" narrowing with a passing test as evidence.

## The general shape

A guard whose collaborator is never injected is always-off and always-silent: `isset($this->logger)` (or#2822), `isset($this->organisationService)` (or#2833, returned **true** → every authed non-admin got every permission). Both read as controls. Neither was one.

⚠️ **When you change which method production calls, every `expects($this->never())->method('oldName')` becomes VACUOUS** — satisfied whether or not the guard works. Found 3 in one PR (JobServiceTest, SourceCallNodeTest, the API-key test). Re-point them at the new name.

## Environment traps from the same session

- ⚠️ **`docker restart` on a WSL/Docker-Desktop container can detach its bind mount** — dir present, contents gone, app silently missing from `occ app:list` while `occ app:enable` says "already enabled". Fix: `docker compose up -d --force-recreate <SERVICE NAME>` (compose service name ≠ container_name).
- ⚠️ **A stale composer autoloader** (0 `Integriq` entries) made every test in a dir fail `Class not found` before AND after any change. `composer dump-autoload`.
- ⚠️ `gh pr merge` printed a fast-forward WARNING over a **successful** merge — verify by content (`gh api …/contents/…?ref=development`), never by exit message.

See [[a-check-that-reads-the-source-cannot-see-the-artifact]], [[a-guard-that-cannot-be-set-is-always-off]], [[the-instrument-reported-success-four-times]], [[a-cancelled-check-is-not-a-failed-check]].

## The fix when two sources agree: MAKE THEM DISAGREE

2026-09-02, dossiq. `LhsRecommendationService::recommend()` was cut over to
evaluate an OpenRegister decision table, falling back to the legacy matrix when
no projection exists. Calling it live returned `warning` and a 200.

**That proved nothing.** The table was PROJECTED FROM the matrix, so both
sources answer identically for every valid triple by construction. A completely
dead cutover — evaluator never called, matrix answering every time — returns
the same 200 and the same `warning`.

The discriminating control: edit ONE rule in the projected table to a value the
matrix does not carry (`pv_plus_bestuursdwang` where the matrix says
`warning`), then call the endpoint. The response carried the table's value, so
the evaluator demonstrably answered. Restore the rule afterwards and re-run the
projection.

🔑 **Whenever a change routes a question to a NEW source that agrees with the
old one, the agreement is the problem.** Introduce a deliberate disagreement,
observe which value comes back, then undo it. Same shape as a negative control
on a test, applied to a live system: the earlier `INSTALLABLE_SLUGS` widening
and the `overheid => government` re-break in this session were the test-suite
version of the same move.

⚠️ Clean up the divergence AND anything the probe created (here: the
`lhsRecommendation` row the call persisted). A discriminating control that is
left in place becomes tomorrow's mystery data.
