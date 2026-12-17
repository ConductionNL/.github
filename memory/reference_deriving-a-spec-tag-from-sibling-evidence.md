---
name: deriving-a-spec-tag-from-sibling-evidence
description: "The SpecTag sniff only checks an @spec tag EXISTS, never that it resolves, so clearing 435 warnings by pasting any path satisfies the gate and ships 435 unverified claims"
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T17:31:05.844Z
  hub: hub_release-and-branch-protection
  visibility: public
---

**`CustomSniffs.Commenting.SpecTag` checks only that an `@spec` tag is PRESENT.
It never resolves the path.** So the cheap way to clear the warnings is to paste
one spec path onto every class and method, which turns the gate green and leaves
a claim nobody verified on each one.

🔑 **A wrong `@spec` is worse than a missing one.** Missing reads as "unlinked".
Wrong reads as "linked and checked", and the next person trusts it.

**Derive it from evidence in the file, never invent it** (dossiq, 435 tags on 172
classes + 263 methods, 2026-09-04):

- for a **method**, the `@spec` of the nearest sibling method above it, because
  the methods of one class serve one capability;
- for a **class**, the most common `@spec` among its own methods;
- 198 of 206 files already carried at least one tag, which made **411 of 435**
  derivable this way.

The 8 files with no tag at all had nothing to derive from. Those 24 were resolved
by reading each file's subject matter against `openspec/specs/`, e.g.
`ZgwController` → `zgw-api-mapping`, `BrokerAssertionResult` →
`zaakportaal-mijngemeente` (the DigiD / eHerkenning SAML broker is specified
there), `SettingsSection` → `admin-settings`.

⚠️ **Where genuinely nothing covers a method, gate-16 accepts a reason-bearing
`@spec exclude {reason}`.** That is honest; a fabricated link is not.

**Two scripting traps this hit, both caught only by counting:**

1. 🔴🔥 The regex for "the docblock above" was `/\*\*(?:[^\n]*\n)*?\*/`, which
   CROSSES `*/` and swallowed every earlier docblock in the file. The
   "is this tag already present?" test then matched a DIFFERENT function's
   `@spec` and dropped the real one. **Seven tags were silently lost**, and the
   diff looked correct because the swallowed text was written back unchanged.
   Only `git grep -c '@spec' | awk '{s+=$2}'` before and after showed it.
   Anchor with `(?:(?!\*/)[\s\S])*?`.
2. The insert reused the STUB's indent for the closing line and left a
   whitespace-only line in each block. Take the indent from the closing `*/`.

🔑 **Conserve-and-count is the check that works for any annotation sweep:** tally
the tag before and after, and require equality (or the exact expected delta).

Related: [[a-gate-finding-is-a-question-not-an-instruction]],
[[hub_ci-lies]].
