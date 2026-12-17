---
name: a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction
description: "A gate annotation whose category list is CLOSED is telling you to fix the finding, not to opt out — taking it with a category that is not true buys green with a false declaration."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-24T05:26:39.568Z
  hub: hub_ci-local-verdicts
  visibility: public
---

shillinq #1196 (2026-08-24): gate-61 `listener-work-placement` flagged
`TenderNedAwardDetectedListener` for `saveObject()` inside another object's
write plus an unbounded `findAll()`. The gate documents an escape hatch —
`@listener-placement inline <category> — <reason>` — so I offered "annotate it
and move on" as an option and the user picked it.

**It was not an available option.** The category MUST be one of four CLOSED
ADR-078 values (`realtime`, `sapi-memory`, `cheap-bounded`, `correctness`), and
the gate says so in its own error: *"A fifth category needs an ADR amendment,
not a new string."* My invented `tenderned-promotion` was rejected. None of the
four was true of a synchronous cross-object write, and `cheap-bounded` on an
unbounded query would have been a lie.

🔑 **A closed category list is the design. It converts "document it away" into
"fix it, or carry the red."** An open free-text reason field is an opt-out; a
closed vocabulary is a classification you must actually qualify for.

🔴 **Turning a gate green with a false category is worse than the red.** The
gate then lies on every future run, and the next reader takes green as
"reviewed and fine". I left the red standing, wrote the reason into the handler
docblock as plain prose (NOT as the annotation), opened shillinq#1198 for the
real deferral, and the user admin-merged with the single known red.

⚠️ **Check the escape hatch's grammar BEFORE offering it as a choice.** I
presented an option I had not verified existed, the user chose it, and I had to
go back and correct the premise. Read the checker's parser (here
`check_listener_placement.py`) before promising what it accepts — same class of
error as [[the-accepted-grammar-must-be-the-executable-one]].

Related: the finding was 100% pre-existing — my diff to that file was renames
only. gate-61 is diff-scoped, so a rename pulls long-standing registrations into
scope, exactly like [[a-rename-detonates-every-diff-scoped-gate]].
