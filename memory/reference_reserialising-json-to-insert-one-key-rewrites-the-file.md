---
name: reserialising-json-to-insert-one-key-rewrites-the-file
description: "json.load + json.dump to add one key reformats every compact inline object in the file; the diff is hundreds of lines and the review value is gone. Insert as TEXT instead."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5a10ff28-2812-4391-a2ff-66cc26a33b93
  modified: 2026-09-07T18:49:40.172Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

Adding one block to a hand-maintained JSON file with
`json.load()` → mutate → `json.dump(indent=N)` **rewrites the whole file**.
These register/manifest fragments deliberately keep small objects on ONE line:

```jsonc
"type": {"type": "string", "enum": ["afdeling", "team"], "title": "Type"},
```

`json.dump` explodes every one of those onto separate lines. Measured on
humaniq 2026-09-07, twice in one session:

| edit | via json.dump | via text insert |
|---|---|---|
| MCP block on 6 schemas | **550 +, 132 -** | **153 +, 6 -** |
| one widget on one page | **1908 +, 1872 -** | **34 +, 0 -** |

Same semantic change. The re-serialised diff is unreviewable, buries the real
edit, and conflicts with every parallel branch touching that file.

🔑 **Insert as text, then validate as JSON.** Find the anchor line, splice
indented lines in, and prove it afterwards:

```bash
python3 -m json.tool <file> > /dev/null && echo "JSON valid"
git diff --stat -- <file>
git diff -- <file> | grep "^-" | grep -v "^---"   # removals should be EMPTY, or only the lines you meant
```

🔑 **The removals line is the tell.** A pure insertion has zero `-` lines. Any
removal you did not intend is the reformatter, not you.

⚠️ Round-tripping is fine when the file is ALREADY in the serialiser's exact
style: `lib/Standards/rules/payroll.json` is indent-2 with no inline objects, so
inserting a corpus rule there produced `12 +, 0 -`. Check first, do not assume.

This is CLAUDE.md's "measure the blast radius first" rule with a specific
signature: the surprise is not in the match count, it is in the diff.

Related: [[a-page-template-drops-a-param-it-does-not-declare]], [[a-committed-generated-blob-goes-stale-on-the-branch]].
