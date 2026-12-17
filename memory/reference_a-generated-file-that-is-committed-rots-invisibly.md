---
name: a-generated-file-that-is-committed-rots-invisibly
description: "When every consumer regenerates a committed generated file first, the committed copy can drift arbitrarily with nothing going red — the regeneration that keeps the build correct is what makes the drift invisible"
metadata:
  node_type: memory
  type: reference
  originSessionId: 29f93596-af13-4f74-9c72-47b315316fa2
  modified: 2026-08-21T00:02:09.776Z
  hub: hub_build-deps-e2e
  visibility: public
---

# A generated file that is also committed rots invisibly (2026-08-21, shillinq)

`src/manifest.d.shell.json` is produced by `scripts/generate-manifest-shell.js`
**and committed to the repo**. Every consumer regenerates it first
(`prebuild`, `predev`, `prewatch`, `pretest:unit`).

🔑 **The regeneration that keeps the build correct is exactly what makes the
drift invisible.** The committed copy can diverge arbitrarily from its source
and **nothing ever goes red**.

It is load-bearing: `src/main.js` builds the routes **and the sidebar menu
tree** from `manifestShell.fragments`; the lazy `require.context` only
backfills each page's `config` and never adds pages or menu entries. A stale
committed shell is a booby-trap for any consumer that does not regenerate.

**Measured:** `development` was stale by **+77 lines / 0 deletions** — the
whole `budget-core-schema` block absent (menu group + 3 children + 6 pages).
Committed **82 fragments / 345 pages / 232 menu ids** against a true
**83 / 351 / 236**. A feature branch independently shipped a shell with ZERO
occurrences of two of its own fragments.

## Writing a validator for a generated artefact

- Run the **real generator CLI** in a `mkdtemp` sandbox — never re-implement
  the projection rules, or the checker drifts from the thing it checks. (The
  generator resolves its output path from its own `__dirname`, so the sandbox
  copy physically cannot write the working tree.)
- ⚠️ **Clean up on `process.on('exit')`, NOT `try/finally`** — `finally` does
  **not** run when a path calls `process.exit()`, and every failure path does.
- **Node builtins only**: each CI check leg is a fresh job without
  `node_modules`.
- **Refuse to pass when it compared nothing**: generator exit ≠ 0, no output,
  empty output, unparseable output, zero fragments/pages, **or fragment count
  ≠ the number of source files on disk**. That last guard is the one that
  catches a generator still emitting plausible output while having stopped
  seeing most of its subject.

⚠️ **SEQUENCING: land a drift gate LAST.** Every branch cut before it carries
its own stale copy and goes red on merge — the gate working correctly, but out
of order it reads as a fleet of sudden failures and blocks the queue.

⚠️ `.gitignore` `node_modules/` with a trailing slash matches a directory but
**not a symlink**, so a symlinked `node_modules` shows as untracked.

Related: [[a-check-that-did-not-run-looks-exactly-like-one-that-passed]],
[[a-diff-scoped-gate-passes-by-not-looking]],
[[a-config-key-no-component-reads-is-a-comment]].
