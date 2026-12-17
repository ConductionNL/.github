---
name: a-logged-catch-around-a-store-write-turns-a-missing-schema-into-silent-evidence-loss
description: integriq posted digital post and dropped every record of it, because the schema was never attached to the register and the write sat in a catch(Throwable) that only logs.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

# A logged catch around a store write turns a missing schema into silent evidence loss

Found 2026-09-19 in integriq. `digitalPostMessage` was declared in
`components.schemas` and was in **neither** `register.integriq.schemas[]` **nor**
`SCHEMA_SLUGS`. `DigitalPostService::SCHEMA` writes the record of what was sent to
that slug, inside a `catch (Throwable)` that only logs.

So **the letter went out and the record of it was dropped, silently, on every send**.
Nothing failed. Nothing alerted. A citizen was posted to and the organisation kept no
evidence that it had happened.

Three ordinary decisions combined into that:

1. A schema declared but never attached to the register. Declaring is not attaching.
2. A write to a slug the store does not know, which is a failure rather than a no-op.
3. `catch (Throwable) { log(); }` around it, which converts that failure into silence.

Any one alone is survivable. Together they are undetectable: the feature works, the
tests pass, and the missing thing is a record nobody looks for until they need it.

🔑 **For every store write, ask what happens when the target does not exist**, and
whether the answer reaches anyone. A catch that only logs is an answer that reaches
nobody.

🔑 **A schema in `components.schemas` proves nothing about whether it is bound.** Check
the register's own `schemas[]` and the slug map, both.

🔑 **The fix must be the attachment, not the constant.** Padding `SCHEMA_SLUGS` to make
a count test pass leaves the store unchanged. Here, detaching the schema again reddens
the sibling assertion, which is what proves the attachment is load-bearing.

Same shape as `sync_item_dead_letter`, and the same family as
[[an-empty-rule-list-means-one-thing]] and [[the-instrument-answers-about-something-adjacent]].
Related: OpenRegister drops unknown configuration keys in silence, see [[or-gotchas]].
