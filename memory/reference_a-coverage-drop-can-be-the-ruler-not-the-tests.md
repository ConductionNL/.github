---
name: a-coverage-drop-can-be-the-ruler-not-the-tests
description: "coverage-v8 v1 counted every physical line; v4 counts executable lines, so the same suite reports 20 points lower"
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-21T05:47:45.010Z
  hub: hub_build-deps-e2e
  visibility: public
---

**A 20-POINT COVERAGE DROP FROM A TOOLCHAIN BUMP IS THE RULER, NOT THE TESTS.**

openbuild, vitest/`@vitest/coverage-v8` 1 → 4 (2026-08-21). Ratchet went red:

```
coverage-ratchet [vitest]: current=64.72%  baseline=85.18  tolerance=0.5%
❌ 64.72% is below floor (84.68%)
```

The suite was **identical**: 1378 tests before and after.

🔑 **READ THE DENOMINATOR, THEN READ ONE FILE'S TOTAL AGAINST `wc -l`.** That second step is what makes it conclusive:

```
             src/App.vue   src/components/ManifestDiff.vue
coverage-v8 v1:   235              367          <- exactly `wc -l`
coverage-v8 v4:    24               57
across src/**: 59,333 -> 10,097 lines, SAME ~200 files
```

v1 treated **every physical line as coverable** — blank lines, comments and Vue template markup included, nearly all trivially "covered". v4 remaps through `ast-v8-to-istanbul` to **executable lines only**. 64.72% of real statements is a *stricter* bar than 89.63% of a file's line count.

So: recalibrate the baseline, do not "restore" the old number — under v4 it is unreachable and meaningless. Put the reasoning in the baseline file itself (a `_note` key; the ratchet tolerates it) so nobody reverts it.

⚠️ **THE SAME CHANGE MOVES THE NUMBER IN BOTH DIRECTIONS ACROSS REPOS.** openbuild 85.18 → 64.72 (baseline set from the inflated denominator); shillinq 0.37 → **10.23** (baseline seeded near zero). Two PRs on the same instrument change looking contradictory is expected — say so in both, or the second one reads as gaming the first.

Only recalibrate where the gate actually FAILS. shillinq's ratchet passed (ratcheting up), so its baseline was left alone: bumping it by hand would assert a floor the change did not earn.

⚠️ **CHECK WHETHER THE RATCHET EVEN RUNS.** openbuild's `frontend-checks` is `["check:manifest","test:l10n","check:gitignore","check:nc-floor","format"]` — the vitest ratchet is NOT in it, and `enable-coverage-guard: true` is the separate PHP clover guard. Fix the stale baseline anyway: it would fail instantly the day someone wires it up.

Related: [[coverage-guard-fails-on-measurement-noise]], [[deleting-covered-dead-code-reads-as-a-coverage-drop]]
