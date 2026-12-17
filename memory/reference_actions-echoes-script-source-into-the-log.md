---
name: actions-echoes-script-source-into-the-log
description: "GitHub Actions echoes a step's SOURCE into the log, so every conditional ::error/::warning it COULD emit appears — grepping the log invented a defect that never fired"
metadata:
  node_type: memory
  type: reference
  originSessionId: 60020fbd-1857-414e-a0ef-142f80c269a8
  modified: 2026-08-16T10:26:45.023Z
  hub: hub_git-safety
  visibility: public
---

🔴🔥🔥 **A GITHUB ACTIONS JOB LOG CONTAINS EVERY WARNING THE STEP *COULD* EMIT, NOT ONLY THE ONES
IT DID.** Actions echoes the `run:` block's source before executing it, prefixed with the
ANSI marker `\x1b[36;1m`. A `run:` block full of `if … echo "::error::…"` branches therefore puts
all of those strings in the log **as source text**, regardless of which branch ran.

2026-08-16, openregister#2510: I grepped the `quality / Hydra Gates` log for
`FAIL|gate-|::error`, read back several `::warning::` lines about `hydra-gates-ref='main'`
predating a flag, and concluded — in a **PR comment**, on shared infrastructure — that the gate
runner was mis-wired, coverage enforcement was withheld and gates had been skipped. Every one of
those lines was echoed source. What the step actually printed was the opposite:

```
hydra-gates @ main reports NOT APPLICABLE separately from SKIPPED — coverage enforcement can be honoured.
[hydra-gates] RESULT: 5 GATE(S) FAILED.
```

🔑 **Filter the echo out before reading**: `grep -vP '^\x1b\[36;1m'`. Then read what remains.
🔑 The tell I ignored: **real output has no `[36;1m` prefix, and a conditional warning that fired
would be accompanied by the state that triggered it.** Five `::warning::` strings all describing
mutually-exclusive conditions cannot all have fired.

⚠️ **A second, independent misread in the same investigation**: selecting the failing job by
PREFIX. `PHPUnit (PHP 8.3` matched the `stable33` cell (green) before `stable34` (red), and the
green cell's log has no `##[error]` anywhere — which reads exactly like "the failure isn't real".
**Select by exact name AND `conclusion == "failure"`.**

🔑 Both errors share one shape: **I searched a log for the string I expected instead of reading
what the tool reported about itself.** Same family as
[[gate-helper-writes-a-log-not-an-exit-code]] — run the tool's own command, read its own
summary line.

🔴🔥🔥🔥 **SAME NIGHT, SAME FAMILY — A SECONDARY RATE-LIMIT 403 READ AS "NOTHING FAILING".**
My merge loop's `failing-checks.js` did `process.exit(0)` printing nothing when the payload would
not parse. GitHub answered a burst of polling (~800 req/h across 8 PRs) with a **secondary** rate
limit; its body is valid JSON with no `check_runs`. The script printed nothing, `comm -23 head base`
saw no new failures, and the loop's next step is **`gh pr merge --admin`**. I caught it because a
manual query returned "no pending checks" and "no failures" for a PR I knew had both.

⚠️ **CORE QUOTA HEADROOM IS NOT EVIDENCE THIS CANNOT HAPPEN** — `rate_limit` reported
**4973/5000 remaining** at the moment of the 403. Secondary/abuse limits are a different bucket
and are not visible in `.resources.core`.

✅ Fix: anything that is not an object with a `check_runs` ARRAY prints `__API_ERROR__` and exits 2.
The sentinel is a name the base side can never produce, so it survives `comm -23` and BLOCKS.
Controlled four ways: 403 body → sentinel, unparseable → sentinel, clean payload → empty/exit 0,
stale-failure-plus-later-success → dedupes to the real failure only.
🔑 **In any loop that can merge, an unreadable answer must be a DIFFERENT value from a clean one.**

🔴🔥🔥 **A BASE WHOSE OWN CHECKS ARE STILL RUNNING IS NOT A BASELINE — AND A TRANSIENT BLOCK MUST
NOT DROP THE PR.** Two defects in the same delta-merge loop (2026-08-16):

1. The loop compared head against a base whose checks had **not finished**. The base therefore
   looked *cleaner than it is*, and the PR's PRE-EXISTING failures read as newly introduced.
   softwarecatalog#527 was BLOCKed on 12 checks — PHPUnit ×6, phpcs, phpmd, phpstan, psalm, E2E —
   every one of which its own `development` carries. Same shape as a `cancelled`/`null` base
   (already recorded), but caused by timing rather than cancellation, so it recurs constantly.
2. On BLOCK the loop did `echo` and **did not re-queue the spec**, so a transient false block
   removed the PR from the run permanently. Five PRs were silently dropped that way.

✅ Fix: wait for the BASE to reach 0 pending before computing any delta, and keep blocked PRs in
the queue so they re-evaluate. 🔑 **"not failing" and "not yet measured" must be different states
in any comparison, on BOTH sides.**

⚠️ Also seen the same day: a PR can go `mergeable=false` (`dirty`) purely from being BEHIND, not
from a real conflict — `git merge origin/development` resolved two of them with **zero** conflicted
files. Check before assuming a conflict needs hand-resolution.

The gates were healthy. The five findings were real openregister debt (gate-7 8 unguarded
`NoAdminRequired` methods, gate-19 847 scenarios missing `@e2e`, gate-25 72 endpoints, gate-26 27
components, gate-84 3 npm supply-chain settings). Correction posted to the PR rather than edited
away.
