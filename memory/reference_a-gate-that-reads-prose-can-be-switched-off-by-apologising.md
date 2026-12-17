---
name: a-gate-that-reads-prose-can-be-switched-off-by-apologising
description: 2026-08-13 — 47 of 65 Hydra gates could be silenced or falsely triggered by a COMMENT; the sentence that switches a gate off is the sentence admitting the debt
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-13T08:55:38.110Z
  hub: evergreen-refs
  visibility: public
---

**A checker asks a question about CODE and answers it by matching bytes of a
FILE. Prose is made of the same bytes.** Surveyed all 65 gates 2026-08-13:
**47 affected, 18 clean.** Two instances were known (19, 50); the survey found
**45 more**. This was never a family of bugs — it is the *default* behaviour of
every checker written before somebody thought about it.

## 🔑🔥🔥 THE COMMENT THAT SWITCHES A GATE OFF IS THE COMMENT THAT ADMITS THE DEBT

| gate | the line that disabled it |
|---|---|
| **7** (IDOR) | `// TODO: throw new OCSForbiddenException when the caller does not own $id.` |
| **3** | `// TODO: verify $uid actually owns this report before returning true.` |
| **14** | `// TODO: wire up 'portalSigningReceiver#viewDocument' once signing lands.` |
| **50** | `// TODO: we should throw new RuntimeException … compare $tok === '' …` |
| **25** | *"we still owe a contract test"* |

**Every one is the sentence a DILIGENT author writes.** gate-7 is the one that
once reported **0 findings across 18 apps while 167 real IDORs sat behind it**;
its known failure mode was false POSITIVES, which is exactly why its silences
were believed. → [[a-gate-that-cries-wolf-gets-its-silences-believed]]

## Three directions, one cause

- **FALSE NEGATIVE** (serious): prose containing the words is accepted as the signal.
- **FALSE POSITIVE** (corrosive): a comment **spends an N-line window**, pushing real
  evidence out of range — or a note about *removed* code scores as that code.
  🔑 **This teaches authors to DELETE THE EXPLANATION**: documented fix red,
  undocumented fix green. The gate then loses the only thing letting a human check it.
- **STRING LITERAL** (adjacent): evidence inside a quoted literal counts.

⚠️ **Four checkers had the mask IN THE SAME FILE and did not apply it to every
read path** — two of them cite this defect class in their own header comments.
**Knowing about a class is not having applied the fix, and a partially-masked
checker looks identical to a fully-masked one from outside.**

## ✅ The fix shape

Strip comment TEXT before building the window; budget in lines of **CODE**;
**preserve line numbering** (blank the text, keep the lines) because findings
report a line number. String-safe, not a naive split — `'https://x'` must not
truncate and `#[PublicPage]` is a PHP 8 attribute.

⚠️ **Use `hydra-gates/scripts/lib/source_scope.py`** (`php_mask`/`markup_mask`/
`js_mask`, offset-preserving). I hand-rolled a **fourth** dialect in `#420` after
citing the `exclusion_reason.py` extraction precedent in my own brief.
⚠️ **`markup_mask` must be HARDENED before the six private `<!--.*?-->` copies are
routed into it** — otherwise the migration fixes the comment half, leaves the
delimiter half armed, and *looks like the class was closed at one site*.

## 🔴 The cure has its own hazard

Writing regexes to read source text produced, in one night: comments-as-evidence,
literals-as-evidence, and a **`py/redos` HIGH-severity exponential backtrack**
introduced by the masking work itself (`#439`). **Time an adversarial input at
two or three sizes — one measurement cannot show a curve.**
🔑 **A ReDoS fix that quietly narrows the pattern is a gate weakening wearing a
security fix's clothes.**

## ✅ How to make a ZERO publishable

Fleet before/after came back **0 → 0 across six repos** three separate times —
the shape that reads *"this fix does nothing."* The sequence that redeems it:
measure the fleet · get zeros · **plant into a COPY of a repo that already carries
genuine findings** · show the arms differ. Results: gate-14 **11 vs 12**, gate-3
**PASS vs FAIL — 1**, gate-45 **PASS → FAIL — 1 in all six**.

⚠️🔥 **THE ENUMERATORS ARE NOT UNIFORM.** gate-50 enumerates via `_enum_tracked`
= `git ls-files`; gate-45's `_a11y_style_files` is `find`-based. **An untracked
plant is invisible to one and visible to the other**, so a probe recipe that works
for one gate silently no-ops for the other. **Count PROBE HITS, not the verdict** —
a planted control that fires on nothing looks exactly like a fix that does nothing.
⚠️ Step (a) *both arms see the defect* is **not** the measurement; step (b) is.

## Related
- [[every-coverage-number-is-a-floor]] · [[an-exemptions-reason-is-a-testable-claim]]
- Live defect it surfaced: openregister `FileOwnershipHandler::transferFolderOwnershipIfNeeded`
  has **no callers — all four are `// TODO: Call …` comments**, and gate-57 called it
  reachable *because the TODOs named it*.
