---
name: lizard-js-ts-parser-merges-functions
description: "lizard up to 1.25.0 misparses JS/TS/Vue - a '<' comparison in an object property value is read as generics and merges or swallows the following functions (terryyin/lizard#549); gate 122 Vue/JS numbers are unreliable until the fixed release"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-measurement-errors
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-05T12:51:38.445Z
  visibility: public
---

lizard 1.24.3 (gate 122's version) and 1.25.0 contain a JS/TS parser bug: `{ ok: xs.length < 3 }` opens a generic-type-parameter skip, and every following function is merged into the enclosing unit or swallowed. The bug was reported by a colleague of Ruben as terryyin/lizard#549, which is closed; the fix is on master and ships in the release after 1.25.0.

The SIG round-2 Vue lane separately saw units close early at index-in-parentheses forms (`String(a[ka[i]])`) and at arrows ending in `|| { ... }`. About 220 Vue methods in openregister went unmeasured. This is probably the same family of bug.

PHP has its own blind spot, separate from #549: a `?>` anywhere in a doc comment (for example `<object?>`) makes lizard stop reading the file. In openregister that hid 74 of 124 ObjectsController units from gate 122 and from the lanes' bar checkers until #5842 changed the comment. Fixing such a comment makes the numbers worse, which is real size and not a regression.

**Why it matters:** Vue/JS/TS unit size and complexity bands, and the SIG rating estimate built on them, can be wrong in either direction. A lane had already reshaped code to dodge the parser before this was known. PHP is not affected by #549, but see the `?>` trap above: PHP numbers can also understate.

**How to apply:** Never change code only to satisfy lizard. Treat Vue/JS/TS gate 122 numbers measured with lizard 1.25.0 or older as unreliable. Record the lizard version in every report, and pin the fixed release in gate 122 once it exists. Related: [[the-instrument-answers-about-something-adjacent]], [[sig-good-code-first-rating-second]].

Second lizard JS trap (3 Nov 2026): an object key literally named `function:` makes lizard 1.24.3 raise IndexError for the whole file (frame stack runs empty), so gate 122 reports the file as NOT measured. Build that key as a computed key through one helper. See lizard-reads-a-function-object-key-as-a-function-keyword.
