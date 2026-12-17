---
name: seven-locales-serve-another-language
description: "gate-103 locale-duplication is red across the fleet because groups of locale files are byte-identical, so choosing Serbian or Czech serves Croatian"
metadata:
  node_type: memory
  type: reference
  originSessionId: c0c5d485-dfc3-4b5e-9df1-7fe144d23bab
  modified: 2026-08-29T11:07:07.012Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

Measured 2026-08-29 on buildiq, and gate-103 is red on `development` too, so it
is not PR-induced. `l10n/*.json` contains groups of **byte-identical** files:

```
7 files share content: bs cs hr mk sk sl sr
2 files share content: de lb
2 files share content: da sv
```

The shared Slavic file holds Croatian/Bosnian text — `'(unnamed)' → '(bez
naziva)'`, `'+ Add schema' → '+ Dodaj shemu'`. So a user who picks Serbian,
Macedonian, Slovak, Slovenian or Czech is served Croatian, and the gate's
wording ("users who chose one language are served the other") is literally
accurate rather than a heuristic. 23 such pairs on buildiq alone.

**Do NOT hand-fix these.** `l10n/*.json` is the translation tooling's output;
editing it by hand puts the formatter and the sync in a fight, and the next sync
overwrites the edit. The defect is upstream — whatever wrote one language's
content into its neighbours — so the fix belongs in the pipeline, not the files.

⚠️ **It blocks unrelated PRs.** gate-103 is FULL-TREE, not diff-scoped, so a PR
touching only `.github/workflows/` fails on it. That is the
[[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]] shape: every
branch is red until the underlying data is fixed, and the only honest options
are to fix the data or to merge with the failure named and understood.

**How to apply:** when a Hydra gate fails on a PR that cannot have caused it,
check the same gate on `development` before assuming the PR broke something —
and say which of the two it is rather than calling it flaky.
