---
name: an-identifier-rendered-where-prose-was-expected
description: "A schema field holding a machine id was concatenated into user-facing copy, so 366 fleet transitions could print a PHP class name to a user, 107 of them with nothing else in the note."
metadata:
  node_type: memory
  type: reference
  originSessionId: 78ef82e9-d142-404d-899b-3299236ada9c
  modified: 2026-09-12T12:46:55.991Z
  hub: hub_ui-layer-traps
  visibility: public
---

`CnStagesWidget`'s note beside a stage was built by concatenating a transition's
`description` AND its `requires`. `description` is the sentence an author wrote.
`requires` is the dependency-injection TAG of a guard class, copied verbatim by
OpenRegister's `TransitionEngine` out of the schema annotation. So the user could
be shown `OCA\Shillinq\Lifecycle\BalanceGuard::isBalanced`.

Measured across the fleet before fixing (nextcloud-vue #1122): **366 transitions
declare `requires`** across shillinq 200, learniq 118, humaniq 30, pipelinq 7,
dossiq 4, buildiq 3, openregister 3, hermiq 1. **107 of them carry no
`description` at all**, so the class name was the ENTIRE note.

**Why it survived review.** Both fields are strings on the same object, both are
optional, and the concatenation reads as generous rather than wrong. Nothing was
undefined, nothing threw, no test failed. It only looks like a defect if you ask
what each field is FOR.

🔑 **The test to apply: for every string you put on screen, name who wrote it.**
A field written by a developer for a machine (a DI tag, a slug, a uuid, a route
name, an enum member) is an identifier. A field written by an author for a reader
is copy. An identifier rendered where copy was expected does not error, it just
reads as gibberish to the one person it was never meant for.

Two corollaries worth keeping:

- **The count is bigger than the main register file.** A first pass measured ~200
  by grepping each app's main `*_register.json`. The real number was 366, because
  apps split declarations across `lib/Settings/register.d/` fragments and mock
  registers. When counting anything fleet-wide, enumerate the files first and say
  which you searched.
- **The fix is not "render it better".** It is to stop publishing it as prose and
  let the field that IS prose carry the note, saying nothing when there is none.
  A move whose only annotation is its guard should be silent, not eloquent.

Related: [[a-rename-must-reach-bare-identifier-keys]] is the same confusion in the
other direction, an identifier treated as text and rewritten.
