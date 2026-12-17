---
name: a-guard-cited-as-authority-that-never-ran
description: "hydra's test-flow-definitions.sh had ZERO CALLERS while three flow definitions cited it BY NAME as the thing preventing their drift. The citations were the evidence people trusted — so the guard's absence was invisible precisely because it was well documented."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-11T17:41:47.854Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

2026-08-11, hydra#529. OpenRegister's flow engine inverted — `type`/`config`
moved from the **edge** to the **node** — and hydra's 11 flow definitions were
left in the old form for weeks. Live census: node-form 14, edge-form 0, while
every file was edge-form.

🔑🔥 **The root cause was not the stale files. It was that
`scripts/test-flow-definitions.sh` had ZERO CALLERS** — not CI, not any script —
**while three flow definitions cited it by name as the thing preventing their
drift**:

    hydra-lock-reaper.flow.json:164            "checks that agreement"
    hydra-applier-live-4-1-proof.flow.json:6   "asserts that this file and
                                                hydra-applier.flow.json stay
                                                structurally identical, so the
                                                two cannot drift silently"
    hydra-sequencer.flow.json:418              "...and test-flow-definitions.sh fails"

None of those guarantees existed. **The citations were the evidence people
trusted**, so the guard's absence was invisible *because* it was well
documented — a duplicate file was even kept on the explicit grounds that the
test made divergence impossible.

## Why nothing caught it

Every layer agreed with every other layer, and none was measured:

- the engine changed
- the live definitions were migrated
- the files were left behind
- the README kept teaching the old rule **and inverted into the trap it warned
  about** — following it produced `$node['type'] === ''`, the exact silent
  pass-through it existed to prevent
- the test kept "asserting" a contract nothing executed it to check, and had
  become the assertion that **rejects every correct graph**

## How to apply

1. **When documentation cites a check by name, verify the check RUNS.** A
   citation is a claim about execution, and it is the cheapest claim to falsify:
   `grep -rn <script-name> --include=*.yml .` A file's presence is not evidence
   it executes — same as [[gate-9-admin-rule-never-matched-a-real-guard]]
   and the doriath l10n-parity checker with zero callers.
2. **Fixing an assertion is worth little until something runs it.** Wiring it in
   is what makes the NEXT drift loud; correcting it only fixes today's instance.
3. **Give a long-unrun guard its own positive control.** A guard with this
   history does not get believed on a green: the CI job now writes a
   deliberately pre-inversion definition, requires rejection, then removes it.
4. ⚠️ **A guard that drifts does not merely go stale — it can INVERT**, and then
   it fails correct work with a message asserting the reverse of the truth. That
   is worse than absent, because it actively redirects the author.

⚠️ **Corollary measured the same day:** an unexecuted guard does NOT imply the
thing it guards has rotted. The two applier files it claimed to keep identical
**were** identical. It means nobody would know either way.

Related: [[my-own-measurements-outran-their-evidence]],
[[dead-gates]], [[stale-checkout-made-me-fix-a-gate-ci-never-runs]].
