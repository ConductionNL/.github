---
name: ifs-dollar-double-quote-mangles-every-path
description: "IFS=$\"\\t\" is bash LOCALE-TRANSLATION, not a tab — it sets IFS to backslash+t, so every path splits at its first 't', git runs in nonexistent dirs, and 186 worktrees reported 'clean'. My positive control passed because it tested git directly, never the xargs harness that produced the numbers."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-19T14:22:26.733Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

🔴🔥🔥 **`IFS=$"\t"` does NOT set IFS to a tab.** `$"..."` is bash's
*locale-translation* syntax (sibling of `$'...'`). It returns the literal
two-character string `\t` — a backslash and the letter **t**. So IFS became
"split on backslash or on the letter t".

Measured 2026-08-19 while reclaiming stale git worktrees:

```bash
# BROKEN — inside xargs -I{}
bash -c 'IFS=$"\t" read -r w b <<< "{}"; scan "$w" "$b"'
```

Every worktree path split at its first `t`:

```
/home/rubenlinde/.pr-triage-tmp/procest-743   ->  w=/home/rubenlinde/.pr-
/home/rubenlinde/audit-wt/hydra               ->  w=/home/rubenlinde/audi
```

`git -C /home/rubenlinde/.pr- status` fails, prints nothing, and `| wc -l`
returns **0**. All 186 worktrees reported `mod=0 untracked=0` — **186 checks
that never ran, indistinguishable from 186 clean worktrees.** I was one step
from deleting worktrees on the strength of it.

✅ Correct: `IFS=$'\t'` (ANSI-C quoting). Tell them apart by eye:
`$'\t'` = single quotes = escape sequences. `$"..."` = double quotes =
i18n lookup, almost never what you want in a script.

🔑 **THE CONTROL MUST COVER THE LAYER THAT PRODUCED THE NUMBER.** I *did* run a
positive control first — planted a modified file and an untracked file, and the
check correctly said "dirty". It passed because it called
`git -C "$wt" ... status` **directly with a correct path**. It validated the
git invocation and never touched the `xargs`+`IFS` harness that actually
generated the 186 rows. A control that shares none of the broken layer proves
nothing about it. Re-run the control **through the real harness**, not
alongside it.

🔑 **Cheap structural fix — make the failure mode impossible to read as a pass.**
Give every per-item check a guard that emits a LOUD sentinel instead of a zero:

```bash
[ -d "$wt" ] || { printf '%s\tBADPATH\tBADPATH\n' "$wt"; return; }
git -C "$wt" rev-parse --git-dir >/dev/null 2>&1 || { printf '%s\tNOTGIT\n' "$wt"; return; }
```

Then assert `grep -c 'BADPATH\|NOTGIT'` is 0. A mangled path can no longer
masquerade as clean. Adding this turned "186 clean" into the true "36 dirty".

⚠️ Same shape as the standing lesson **a thing NOT MEASURED is SUBTRACTED AS
THOUGH IT PASSED** — here the subtraction happened 186 times in one command.

⚠️ Second contamination in the same task: **`git status` WRITES the index**, so
`.git/index` mtime and the git-dir mtime are useless as "when was this last
worked on" signals *after you have scanned*. 41 worktrees read as `idx_age=0h`
purely because I had just measured them; the git-dir mtime read 0h for all 203.
Use the **worktree admin `HEAD` mtime** and the **last-commit date**, which a
scan does not touch — and always look at each signal's DISTRIBUTION before
folding them into a min(), or the contaminated one silently wins.

Related: [[submodule-worktrees-inherit-core-worktree]] (the *other*
instrument failure in this same task) ·
[[an-expression-of-a-pattern-matches-the-pattern]] ·
[[my-own-checkout-contaminated-my-measurement]] ·
[[gate-helper-writes-a-log-not-an-exit-code]] · [[patterns]]
