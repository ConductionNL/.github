---
name: a-writer-that-reserialises-reformats-the-whole-file
description: "Removing one l10n key rewrote 29,500 lines because the sanctioned tool rebuilt each file from a parsed object instead of editing it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 72b7dfd3-103d-4c12-a467-30c0343465d0
  modified: 2026-08-31T21:32:41.673Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

**A tool that parses a file and re-serialises it imposes ITS formatting on every line, so a one-key edit arrives as a whole-file rewrite.**

2026-08-31, opencatalogi. Removing the single unused key `"Refresh dashboard"` with the project-sanctioned `scripts/l10n-ai.js rm` produced **29,524 insertions / 29,561 deletions across 37 locale files**. Net 37 lines, but every other line was rewritten. `serializeJs()` rebuilt each catalogue from the parsed object with **tab indent and case-insensitive sorted keys**, while the committed files use **four spaces in extraction order**.

🔑 **The discriminator: run the formatter alone on an UNTOUCHED file.** `npx eslint --fix l10n/nl.js` changed **0 lines**. So the reformat was the writer, not config drift, and "the repo is just out of format" was wrong.

🔑 **The fix is round-trip identity, and it is assertable.** Have the loader return the style it found (`indent`, `trailingComma`), have the writer put it back, and preserve key order:

```js
const t = loadJsTranslations(p)
serializeJs(t) === fs.readFileSync(p, 'utf8')   // must be true for EVERY file
```
Old writer: `false`. Fixed writer: `true`, 37/37. The removal became **37 files, 37 deletions**.

⚠️ **Two more traps in the same tooling.** `clean-l10n.js --apply` proposed removing **87** keys where `check-l10n.js` reported **1 unused**: it scans only `t('app', ...)` in `src/`, missing strings reached server-side or through manifest copy. 86 false positives, and the dry-run is the only warning. And `l10n/*.js` is **generated from `l10n/*.json`** by `build-l10n-js.js`, so editing the `.js` is editing a build artefact: `check:l10n` fails if the key stays, `check:l10n-js` fails if it leaves the `.js` only. Remove it from the `.json` and rebuild.

Related: [[fixing-one-instance-of-a-defect-class]] · [[would-the-instrument-say-the-same-thing-if-it-were-broken]]
