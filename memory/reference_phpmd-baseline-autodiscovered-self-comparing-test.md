---
name: phpmd-baseline-autodiscovered-self-comparing-test
description: "PHPMD auto-discovers `phpmd.baseline.xml` in the working dir even without --baseline-file — so testing 'does the baseline do anything?' by removing the FLAG leaves it active in BOTH arms. A self-comparing test that measured 0 when the real answer was 153."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-04T00:25:39.616Z
  hub: hub_quality-phpmd
  visibility: public
---

2026-08-03. An agent reported `decidesk/phpmd.baseline.xml` as *"stale dead weight —
identical finding counts with and without it, so it suppresses nothing."*
**It suppresses 153 findings.**

🔑 **PHPMD AUTO-DISCOVERS a file named `phpmd.baseline.xml` in the working
directory, whether or not `--baseline-file` is passed.** The test removed the
*flag*, not the *file* — so the baseline was active in **both arms**. Both
measurements were of the same configuration, and identical counts were the
inevitable result rather than evidence of anything.

Proved by moving the FILE aside:

    baseline present -> 0 findings
    baseline absent  -> 153 findings
    restored         -> 0 findings

**Why this was dangerous, not merely wrong.** I relayed "suppresses nothing" into
three separate agent briefings and suggested deleting it as *"protection it does
not provide"*. Acting on that would have turned decidesk's phpmd CI job red on
153 real findings — a self-inflicted outage sourced entirely from a test that
could not have produced any other answer.

🔑 **The general shape: a control test where the "control" arm and the "treatment"
arm are the same configuration.** Ask of any A/B: *what would make these two arms
actually differ?* If you cannot name the mechanism, you are measuring one thing
twice. Same family as [[hermiq-sidecar-egress-jail-optional-and-inactive]]
(every jail assertion was a grep over its own source) and
[[spec-wording-a-noop-satisfies]].

⚠️ **A near-identical false zero in the same session**: `phpmd … 2>/dev/null |
grep -c` returns **0** both for "clean" and for "produced no parseable output".
It survived until deleting the baseline contradicted it. Never let a count come
from a pipeline that can swallow the error stream.

⚠️ **CORRECTION, measured 2026-08-04:** PHPMD discovers the baseline **next to the
RULESET file** (`phpmd.xml`), **not** the working directory. So moving the file
out of the cwd — or changing the cwd — measures nothing either. The only
reliable arm is moving the baseline away from the ruleset's directory.

**How to apply:** to test whether a suppression file is load-bearing, **move the
FILE relative to the RULESET**, not the flag and not the cwd — and read the
tool's auto-discovery rules first. Then verify the arms differ by something
other than your intent.

Related: [[reference_green-but-dead-check-strict]], [[always-fix-preexisting]].
