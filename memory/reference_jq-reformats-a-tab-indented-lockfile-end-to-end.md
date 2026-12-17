---
name: jq-reformats-a-tab-indented-lockfile-end-to-end
description: "Editing package.json/package-lock.json with jq silently reformats the whole file when the repo indents with tabs, turning a 6-line bump into a 22174-line diff."
metadata:
  node_type: memory
  type: reference
  originSessionId: fa07acd5-0910-477e-a459-50cf9da6b01f
  modified: 2026-08-31T02:52:41.465Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

`jq` writes **2 spaces**. Several fleet repos indent their `package.json` and
`package-lock.json` with **TABS**. Editing one field with jq therefore rewrites
every line in the file, and the exit code is 0 either way.

Measured 2026-08-31 sweeping `@conduction/nextcloud-vue` to 2.25.1:

| repo | indent | diff |
|---|---|---|
| thematiq | TAB | **22,174 lines** (11,160 +/-) |
| decidiq, buildiq, planninq | spaces | 5 to 6 lines |

The bump itself was correct in all four. Only thematiq's *formatting* exploded,
and a verify step that checks "did the version field land?" passes happily.

🔑 **Detect the indent and match it:**

```bash
JQI=""; head -2 package-lock.json | tail -1 | grep -q $'^\t' && JQI=--tab
jq $JQI '...' package-lock.json > tmp && mv tmp package-lock.json
```

🔑 **The catch is `git diff --stat`, not the exit code.** A one-field edit that
reports thousands of changed lines has reformatted the file. Same class as
[[a-lockfile-regeneration-shipped-a-component-rework]] and the
CLAUDE.md rule that scripted edits are judged by the diff, never by the command
succeeding.

⚠️ jq round-trips a space-indented lockfile **byte-identically**
(`jq . file > out && diff file out` is empty), which is exactly why the tab case
is easy to miss: the technique looks proven on the first repo you try it on.

See [[npm-install-package-lock-only-re-resolves-the-whole-tree]] for
why the edit is done with jq at all instead of letting npm write the file.
