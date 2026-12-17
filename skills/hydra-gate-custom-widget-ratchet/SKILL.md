---
name: hydra-gate-custom-widget-ratchet
description: Govern the growth of custom `kind:"widget"` component-registry entries (the ADR-036 five-kind registry passed to `CnAppRoot`) per ADR-049 Decision 1 — the built-in-first rule for widgets. Two mechanics, both diff-scoped per ADR-020 — Justification, any `kind:"widget"` entry ADDED or MODIFIED in the PR without a `_note` fails with the canonical spec message; Ratchet, the app's total custom-widget count on the PR head must not exceed the count on the base ref (growth fails even with a `_note`, unless an in-scope entry carries `@custom-widget-ratchet exclude {reason}`). Library built-in widget keys (`object-table`, `card-grid`, `form-renderer`, `map-viewer`, `chart`, `stats-block`, `wiki-renderer`) are never counted. Wired into `scripts/run-hydra-gates.sh` as gate 29. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, widgets, manifest-v2, ratchet, adr-049, adr-036, adr-020]
---

## Purpose

ADR-036 ratcheted custom **pages** to a rare escape hatch; custom **widgets**
never got the same treatment — a 2026-07-05 fleet audit found ~30 bespoke
widget components, nearly all rendering the same surface a built-in
`object-table` / `stats-block` manifest entry can express declaratively.
ADR-049 Decision 1 closes the gap: when a built-in widget type can express a
surface, apps MUST use it; a surviving custom `kind:"widget"` registry entry
MUST carry a `_note` saying why no built-in fits, and the per-app custom
count may only hold steady or shrink. This gate is the mechanical enforcer.

Normative text: `hydra-gate-custom-widget-ratchet` spec (in the
`declarative-widget-vocabulary` change) + the `manifest-v2` spec's
"Built-in-first rule for custom widgets".

## Check

The gate lives inline in the `conduction/hydra-gates` runner (Gate 29); the
validator is the package's `scripts/lib/check_custom_widget_ratchet.py`. Logic:

1. Collect ALL `src/**/*.{js,ts,vue}` candidates (not pre-filtered by the
   changed-files set — the ratchet count is app-wide, so unchanged files
   contribute identically to both sides of the comparison).
2. Extract every `kind: "widget"` registry entry (the `{ kind, component }`
   object registered on `CnAppRoot`'s `registry` prop), skipping the library
   built-in widget keys. Comment/string content is masked so commented-out
   entries never count.
3. Diff-scope per ADR-020: with `--scope-to-diff` the helper self-scopes via
   `HYDRA_GATE_BASE_REF` + `git diff -U0` — only entries whose lines are
   ADDED or MODIFIED in the PR are checked for a `_note`. Untouched legacy
   entries never block a PR. When no changed file declares a `kind:"widget"`
   entry at head or base, the gate is a silent no-op pass and the ratchet is
   not computed. (Builder full-repo runs leave the env unset: every custom
   entry needs a `_note`; no ratchet — there is no base to compare against.)
4. Justification: each in-scope entry without a `_note` prints the canonical
   failure block (`registry["<key>"] is kind:"widget" without a _note — …`).
5. Ratchet: compare the app-wide custom-widget count at head vs base
   (deleted/renamed files counted on the base side). Growth fails unless an
   in-scope entry carries `@custom-widget-ratchet exclude <reason>` in a
   comment inside the entry object or on the three lines directly above it
   (a bare marker without a reason does not count; the `_note` is still
   required). The gate always reports
   `[gate-29] custom-widget-ratchet: base=N head=M delta=±K` so migration
   PRs can demonstrate the count shrinking.

## Fix action

For each justification finding, first ask whether the surface is a list,
table, or stat — if so, delete the custom component and declare a built-in
`object-table` / `stats-block` widget entry in the manifest instead
(ADR-049 Decisions 2/3/7 cover self-fetching `source`, columns, formatters,
row `actions[]` including `object-op` mutations, and grouped KPIs). Only a
genuine one-off (real-time chat panel, bespoke analytics canvas) keeps its
registry entry, with a `_note: "<why no built-in widget fits>"`.

For a ratchet finding, the compliant paths are: express the new surface as a
built-in widget, or remove/convert an existing custom widget in the same PR
so the count holds steady or shrinks. A documented exception
(`@custom-widget-ratchet exclude <reason>`) is the last resort for a
justified one-off that must grow the total. Re-run
`./scripts/run-hydra-gates.sh --scope-to-diff` and confirm gate 29 reports a
non-growing delta and zero findings.
