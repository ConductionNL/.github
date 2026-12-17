---
name: eslint-fix-hoists-imports-above-the-spdx-header
description: "eslint --fix moved two imports above a file's SPDX/licence header, and prettier, eslint and all 78 hydra gates including gate-1 spdx-headers then passed"
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-09-05T13:42:50.421Z
  hub: hub_ci-probe-design
  visibility: public
---

`npx eslint <file> --fix` on a new spec (perfectionist/sort-imports) did not
reorder the imports in place. It **hoisted two of them to line 1, above the
`/* SPDX-FileCopyrightText ... */` header comment**, leaving the licence block
stranded in the middle of the file.

**Measured, not assumed.** I reproduced the broken state deliberately and ran
everything against it:

| check | verdict on the broken file |
|---|---|
| `npx prettier --check` | exit 0 |
| `npx eslint` | exit 0 |
| `hydra-gates run .` | **ALL 78 APPLICABLE GATES PASSED** |
| `[gate-1] spdx-headers` | **PASS** |

So the one gate whose entire job is the licence header does not notice that the
header is no longer the header. Nothing in the repo does.

🔑 **The tell is that `--fix` reports success and the file still lints.** The
fixer's exit code says the rule is satisfied, which it is. What it does not say
is where it put the code to satisfy it.

**How to catch it:** after any `eslint --fix` on a file that carries a header,
`head -3 <file>` and confirm the comment still starts the file. One line, and it
is the only thing that sees this. See [[hub_ci-lies]] for the wider family of
instruments that answer confidently and wrongly, and [[read-the-exit-code-not-the-summary-line]] for reading
`$?` rather than a summary.

Related: the CLAUDE.md rule that scripted edits must be verified by reading the
diff, never by a match count, applies to autofixers too. `--fix` is a scripted
edit somebody else wrote.
