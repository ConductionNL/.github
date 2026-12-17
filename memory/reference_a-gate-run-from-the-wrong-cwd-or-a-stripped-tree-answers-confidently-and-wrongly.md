---
name: a-gate-run-from-the-wrong-cwd-or-a-stripped-tree-answers-confidently-and-wrongly
description: gate-107 reported every app failing, then every app passing, from input shape alone — three false fleet verdicts in one session
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

Running a hydra gate against anything other than a **full app checkout, with
the shell cd'd into it**, produces a confident wrong answer. Three separate
false verdicts in one session, 2026-09-04:

1. **`git archive origin/development src`** (only `src/`) → gate-107 said
   *"no Reports entry"* for twelve apps that all had one.
2. **Passing the app dir as an ARGUMENT without `cd`** → the gate resolved
   `src/manifest.json` relative to the CWD, found the superrepo's, and reported
   `checked:0` for every app.
3. **No `node_modules`** → `check_icon_vocabulary.py` skips the "does this icon
   exist upstream?" rule silently and reports **0 failures**. A *stale*
   `node_modules` is worse: it reported **34 failures** in filinq for icons that
   exist, which evaporated after `npm ci`.

🔑 `cd "$app" && node .../check_app_chrome.js .` on a tree from
`git archive origin/development` (no path filter). Anything else is not a
measurement.

🔑 **The tell is uniformity.** All twelve failing identically, or all twenty
passing at once, is the instrument — not the fleet. The same tell caught a
hand-rolled checker that called 58 hrmq menu entries broken (it did not expand
`pageInstances`/`templateRef`) and 2 launchpad entries broken (their `route` is
a PATH, not a page id). Both were zero real defects.

Related: [[read-the-exit-code-not-the-summary-line]],
[[a-borrowed-node-modules-fabricates-a-defect]],
[[a-stale-vendored-gate-package-invents-failures-and-hides-one]].

- Same family for linters, 19-22 Sep 2026:
  - phpcs on a copy of a file under `/tmp` reported nothing, not even the file header, because the ruleset filters by path.
  - Prettier on a copy outside the repo cannot resolve `@nextcloud/prettier-config`, so I called a format failure "inherited" when it was mine.
- Always lint the file in place, inside the clone that holds the config.
