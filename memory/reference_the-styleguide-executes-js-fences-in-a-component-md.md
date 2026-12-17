---
name: the-styleguide-executes-js-fences-in-a-component-md
description: "vue-styleguidist COMPILES every ```js fence in a component's .md as a live example, so a bare method definition breaks the Deploy Dev Styleguide job with an unattributed SyntaxError"
metadata:
  node_type: memory
  type: reference
  originSessionId: c73df97d-c68f-41b8-aba4-2a7b1abbf00e
  modified: 2026-09-02T10:00:00.893Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

**A fenced ```js block in `src/components/CnX/CnX.md` (or its
`docs/components/cn-x.md` fallback) is an EXECUTABLE EXAMPLE, not a code
sample.** vue-styleguidist compiles it. A snippet that is not a valid
standalone expression or statement fails the whole build.

Broke `Deploy Dev Styleguide` on nextcloud-vue 2026-09-02 with:

```
SyntaxError: Unexpected token (1:15)
SyntaxError: Unexpected token (1:15)
##[error]Process completed with exit code 1.
```

**Nothing else.** No filename, no component, no snippet. Column 15 was the `(`
of a documentation snippet that opened with a bare method definition:

```js
async onConfirm(formData, dynamic) {   ← not valid standalone JS
```

## Why it is easy to miss

- The same file already had a ```js fence that built fine, because it held an
  **array literal** — a valid expression. The fence language is not the
  problem, the snippet's shape is.
- `check:docs`, `check:jsdoc` and `check:docs-fresh` all pass: none of them
  compiles examples.
- The styleguide job is `documentation-dev.yml`, a SEPARATE workflow from
  `code-quality.yml`, so it does not appear among the `quality /` checks a
  quick scan reads.

## Fix

Mark it non-executable with the `static` modifier — the repo already uses this
for `vue` fences:

    ```js static

🔑 **Bisect it by workflow history, not by reading the log.** The error names
nothing, so the only cheap attribution is:

```
gh run list --repo <r> --workflow=documentation-dev.yml --limit 8 \
  --json headBranch,headSha,conclusion,createdAt \
  --jq 'sort_by(.createdAt)|reverse|.[]|"\(.createdAt) \(.headSha[0:8]) \(.conclusion)"'
```

A success→failure boundary on consecutive `development` shas names the merge.

⚠️ To reproduce locally the styleguide needs its OWN install and the root
validator built first: `npm ci && npm run build:validators && cd styleguide &&
npm install && npm run build`. `npm ci` in `styleguide/` fails (no lockfile
there), and without the install `npm run build` exits **127** with
`vue-styleguidist: not found` — which is not a pass.

See also [[hub_ci-lies]] · [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]]

## Recurrence 2026-09-03 (this was already written down, and still cost 2 CI cycles)

It happened again via #944, and I rediscovered it from first principles because
this file sits in a hub and the index line did not name the symptom.

Two additions that were not here before:

- **Fix the CLASS in one pass.** Styleguidist reports only the FIRST syntax
  error per build, and `Documentation (Dev)` is push-only, so each round trip is
  a full CI cycle. Scan every parsed example file at once:
  `src/components/*/*.md` plus `docs/components/*.md`, for a bare ```js fence
  whose first line matches `^(async )?\w+\s*\(`. That found **7** instances;
  fixing them one at a time would have taken six more cycles.
- **The docs/ fallback IS compiled.** `getExampleFilename` falls back to
  `docs/components/<kebab>.md` for a component with no co-located `.md`, so
  those fences execute too. 5 of the 7 were there.
- 🔑 **Validate before merging**: `gh workflow run documentation-dev.yml --ref <branch>`.
  The workflow is push-only, so PR CI never sees it and the first signal would
  otherwise be a red `development`.
