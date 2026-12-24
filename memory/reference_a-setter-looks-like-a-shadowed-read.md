---
name: a-setter-looks-like-a-shadowed-read
description: A rewrite tool that fixes a shadowed READ will silently destroy a SETTER, because an assignment target is indistinguishable from a read by pattern alone.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

Two ADR-084 branches carried helpers that **receive** an object service as a
parameter but read `$this->objectService` instead. Real defect, silent: the
property holds the same service, so it works until a caller passes a different
one — the only reason the helper takes a parameter.

The sweep that fixed 15 of those also hit `setContext(?object $objectService)`,
whose body is `$this->objectService = $objectService;` — a **setter**. Rewriting
the "shadowed read" produced `$objectService = $objectService;`, a
self-assignment no-op that would have left every ZGW rule without its service.

🔑 **A read and an assignment TARGET look identical to a pattern.** Anchor on
what is to the LEFT of `=`, and exclude it. Constructors escaped only because
those apps use promoted properties — that was luck, not design.

🔑 The tell was cheap and I nearly skipped it: `grep -E '\$(\w+) = \$\1\s*;'`
for self-assignment, plus reading the `+` lines that assign. Both are one
command. I ran them only because the PR diff was suspiciously **1 line**.

🔴 I had already opened the PR when I found it. **A one-line diff deserves more
scrutiny than a large one, not less** — it means the tool found almost nothing,
which is either a clean bill of health or a tool that fired on the wrong thing.

Related: [[rename-crossing-boundaries]],
[[my-briefs-amplify-agents-narrow]].
