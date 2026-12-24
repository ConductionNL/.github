---
name: my-own-gate-tripped-the-suite-that-catches-gates
description: "Gate 97 (written as 96, renumbered after a collision) reported PASS over a scope excluding every planted defect — the .github#374 shape — and I had written and reviewed it as 'deliberately full-tree'; the suite made me prove it instead of asserting it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-26T09:49:51.947Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥 **A HONESTLY-WHOLE-TREE GATE AND A SCOPE-FOOLED GATE PRINT THE SAME WORD.**

2026-08-26. Wrote gate 97 (`system-elevation-reachability`, ADR-099 rule 9 —
authored as 96 and renumbered when #581 landed `manifest-copy-style` on that
number first; a gate id is a citation key, so it moved in the runner, the
fixture and the ARM 6 allowlist together),
deliberately full-tree, with a paragraph in its own header explaining why a
boundary cannot be established from a diff. Ran the package suites.
`test_gate_empty_scope_never_passes.sh` failed:

> gate(s) 96 reported PASS over a scope that excludes every planted defect —
> this is the .github#374 defect. Each of them printed the same word as a gate
> that read the whole tree and found it clean.

I had written it, reviewed it, and believed the paragraph. The suite did not care
what the header said; it cared what the run did. **The instrument was right to
stop me, and the belief was the thing it stopped.**

🔑 The suite's own message names the remedy and its condition: *"do NOT add it to
`_ARM6_ALLOWED` unless you can state what it computed."* That is the whole test —
not "is it full-tree" but "can you say what it read". Gate-68's allowlist entry is
the model: it MEASURES that its log is byte-identical at both scopes rather than
arguing that it must be.

So I measured: `check_system_elevation.py` reads no scope input at all — no
`BASE_REF`, no diff, no file list — it walks `lib/` itself, so there is no code
path by which a scope could reach it. On the ARM 6 fixture it prints its terminal
line identically at full scope and at `--scope-to-diff --base HEAD~1`. THEN the
allowlist entry is honest.

⚠️ It is deliberately absent from that suite's ANTI-WIDENING list: nothing in
that fixture elevates, so "FAIL the planted tree at full scope" is not a reachable
verdict there. The equivalent control lives in its own
`gate-acceptance/system-elevation` bundle, whose planted arm FAILS and whose clean
arm PASSES on a tree built for it. An allowlist entry with no control somewhere
is how a gate goes permanently quiet.

## The gate-authoring checklist this produced

- **Fixture both arms.** `planted/` must FAIL *and name its subject*; `clean/`
  must PASS. The acceptance matrix ratchets this — a new gate cannot land
  untested without an entry in `UNCOVERED.md` giving a reason.
- **Mask comments and strings before matching.** Without it, the gate's own
  docblock fails it. Gate-2 was rewritten for exactly this after a comment saying
  `never use var_dump( here` was reported as a finding. Put the mention in the
  CLEAN fixture arm — twice, once in prose and once in a string — so the mask is
  load-bearing rather than decorative.
- **Decide the escape hatch deliberately.** Gate 96 has NONE, and that is the
  design: an escape hatch on a "do not elevate" rule gets used exactly when
  somebody is making a refusal go away, and a reason written in that moment reads
  identically to a legitimate one afterwards. See
  [[a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction]].
- **State what it cannot see, in the helper's own docblock.** A dynamically
  dispatched call is invisible to a static gate. It guards against DRIFT; it does
  not prove absence. Say so, or a green gets read as the stronger claim.

## Also measured that day

`bash tests/run-helper-suites.sh` exits **0** with `failed: 2` in its summary.
Read the summary, not the exit code. One of the two was mine; the other
(`test_gate_45_to_55_acceptance.sh`) refuses to run without `ajv` and says so
rather than emitting a false verdict — the right behaviour, and it looks
identical to a real failure in the tally.

See [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[a-diff-scoped-gate-passes-by-not-looking]].

## Two more, the same day

**A SLUG-BASED SEARCH THAT SILENTLY FAILS TO NORMALISE REPORTS ZERO, AND ZERO
LOOKS LIKE AN ANSWER.** Deciding whether five relocated specs could move wholly
out of hermiq, I counted citations by deriving each requirement's ANCHOR SLUG and
grepping for it. Every requirement in all five specs came back **0** — which
would have licensed deleting them. Counting by spec PATH instead returned 11, 14,
10, 15 and 1. My normalisation produced `write-destructive` where the tags carry
`writedestructive`, so the zeros meant "my slug rule differs", not "nobody cites
this".

🔑 gate-46 accepts BOTH slug rules for exactly this reason (`slugify` and
`gh_slugify` part company on punctuation inside a word). A search of my own that
implemented only one was never going to agree with the tags.
🔑 The general form: **when a search returns zero, find a second search with a
different failure mode before believing it.** The path-based count could not be
fooled by normalisation, which is why it was the one to trust.

**A NEWLY-MERGED FULL-TREE GATE TURNS EVERY OPEN PR RED AT ONCE — AND EVERY
SESSION RACES TO FIX THE SAME FINDINGS.** gate-96 (`manifest-copy-style`) merged
mid-afternoon and immediately failed hermiq#563 on three em-dashes in copy that
branch never touched. I fixed them; another session fixed the same three in
hermiq#566 and merged first, so my next `git merge origin/development` conflicted
on `src/manifest.json` — two identical intents, one file. Resolution is `--theirs`
and drop your own; the work was never the point.

🔑 Before fixing a fleet-wide finding a full-tree gate just surfaced, check
whether `development` already carries the fix. It is the cheapest possible check
and it is the difference between a commit and a conflict.
