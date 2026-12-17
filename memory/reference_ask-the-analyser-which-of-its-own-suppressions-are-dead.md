---
name: ask-the-analyser-which-of-its-own-suppressions-are-dead
description: "Ask the analyser which of its own suppressions are dead"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  visibility: public
---
# Ask the analyser which of its own suppressions are dead

**dossiq, 2026-09-19.** `check:debt-ratchet` was red on five metrics. The two
largest were `psalm.inlineSuppressions` (416 against a baseline of 295) and
`phpmd.suppressWarnings` (386 against 281). Both looked like a refactoring
programme. **222 of them suppressed nothing at all**, and removing them
revealed not one finding.

🔑 **A ratchet counts ANNOTATIONS, not findings.** A suppression that hides
nothing costs exactly as much as one that hides a real problem, and it is free
to remove. So before touching code, ask each analyser about its own
suppressions.

## psalm answers directly

```
psalm --find-unused-psalm-suppress
```

128 were never used on dossiq. Most were `@psalm-suppress PossiblyUnusedMethod`
where `psalm.xml` already set `PossiblyUnusedMethod` to `errorLevel="suppress"`
globally, so the inline copy could never have fired.

🔴 **Check WHY it reads unused before believing it.** A suppression for an issue
that unused-code detection would not raise reads as "unused" for a second,
wrong reason. Confirm `findUnusedCode="true"` in `psalm.xml`, and confirm the
issue is in the global `issueHandlers` list. Two causes, one message.

## phpmd has no such report, so measure it

1. copy `lib/` to a scratch dir and strip **every** `@SuppressWarnings`,
2. run **both** rulesets over the copy: `phpmd.xml` AND hydra-gates'
   `phpmd-unusedparams.xml`,
3. match each suppression against the findings that then appear inside its own
   declaration,
4. remove the unmatched ones and **re-run phpmd: the finding count must not
   move**. If it rises, some were load-bearing.

🔴 **STEP 2 IS THE WHOLE THING.** The first pass ran only `phpmd.xml` and
declared 217 dead, 9 of them `UnusedFormalParameter` on background-job `run()`
methods. That rule lives in the OTHER ruleset, which had not been run, so those
suppressions looked dead only because nothing could have fired. With both
rulesets the honest answer was 94. Same shape as
[adjacent-answer](reference_the-instrument-answers-about-something-adjacent.md):
the instrument answered about a ruleset, not about the app.

Step 4 is the proof: 104 findings before, 104 after.

## A tag's description belongs to the tag

🔴🔥 **REMOVING ONLY THE ANNOTATION LINE ORPHANS ITS PROSE.** The first attempt
deleted 222 tag lines and left 56 lines of explanation behind, which produced
doubled blank comment lines, **128 phpcs sniff failures**, a `@SuppressWarnings`
rationale turned into a docblock description starting in lower case, and
`phpcbf` exiting with a stack trace instead of fixing them.

Per PHPDoc a tag's description runs until the next tag, a blank comment line,
or the end of the block. Remove the tag WITH that description, then collapse a
doubled blank comment line and a blank line before `*/`.

Verify against the base, not against zero: phpcs was `0 errors and 5 warnings`
before and after, byte for byte.

## Result

```
psalm.inlineSuppressions   416 -> 288   (baseline 295, now under it)
phpmd.suppressWarnings     386 -> 292   (baseline 281, was +105, now +11)
```

The 15 that remain are load-bearing, and that was checked too, not assumed:
`eslint --report-unused-disable-directives` reports none, phpstan errors on an
unmatched ignore and is green so all 12 match, and the extra `phpunit.skips`
are environment-conditional.

🔑 **Do not hand-lower `.debt-baseline.json` while the gate is red.**
`debt-ratchet.js` tightens the baseline itself on a run where nothing went up.
Lowering it by hand mid-red is an edit nobody can audit later.
