---
name: a-pre-commit-hook-regenerated-the-file-inside-the-commit-that-edited-it
description: docs/features.json is GENERATED; the pre-commit hook rebuilt it from openspec/features.overlay.json and silently restored the entry inside the same commit that removed it
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T04:47:40.248Z
  hub: hub_ci-probe-design
  visibility: public
---

**`docs/features.json` is generated. Editing it by hand is undone inside the same
commit**, by `.githooks/pre-commit`, which prints one line and exits 0:

```
pre-commit: docs/features.json regenerated from openspec/features.overlay.json.
```

Measured on dossiq 2026-09-03. The retirement commit removed the
`parafeerroute-engine` entry from `docs/features.json`, the hook regenerated the
file and `git add`ed it, and the commit shipped with the entry **still present**,
still advertising "Parafering en mandaat" as `stable` with a `docsUrl` pointing at
a spec that does not exist. `git diff` after committing was clean, because the
working tree and the commit agreed. Only re-reading the COMMITTED file found it.

🔑 **The source is `openspec/features.overlay.json`**, plus `openspec/specs/`.
Edit there, then regenerate with the hook's own script:

```
python3 .git/extract-features.py --app-root .    # cached by the hook
```

The hook fires whenever staged changes touch `openspec/`, fetching
`extract-features.py` from ConductionNL/.github. CI's `features-check` only
VERIFIES; generation happens locally.

The general shape: `git add` + commit is not the last writer. A hook can rewrite
the index after you stage and before the tree is recorded, so **the evidence is
`git show HEAD:<path>`, never the working tree**. `core.hooksPath` is
`.githooks`, set by `npm install` / `composer install`, so a fresh clone has it.

Related: [[git-commit-takes-the-whole-index-not-your-paths]],
[[hub_ci-lies]].

- 21 Oct 2026 (dossiq): the hook's features extractor, downloaded from the shared ConductionNL/.github repo, rebuilt docs/features.json from the specs only, so the `category` field was dropped on every commit that touched a spec and broke a dossiq dashboard test twice. Fixed in .github #860: the script now keeps fields the specs do not supply (every app using it gets the fix). Side effect: to remove an optional field for good you must also delete it from docs/features.json, or it is carried over. dossiq now also writes `category` in the specs. Unchecked: the docs-site `extractFeatures.js` may need the same fix if it writes docs/features.json.
