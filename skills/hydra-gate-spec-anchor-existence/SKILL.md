---
name: hydra-gate-spec-anchor-existence
description: Enforce that every `@spec openspec/...` PHPDoc/JSDoc tag in changed files points at an existing file AND (when a fragment is present) an existing section anchor. Complements gate-16 (spec-coverage) which only checks presence of the tag — this gate checks the tag's target actually resolves. Observed 2026-07-03 on opencatalogi#85 where `@spec openspec/specs/federation/spec.md#requirement-directory-self-detection` pointed at a non-existent requirement. Diff-scoped per ADR-020 so legacy broken anchors never block an unrelated PR. Invoked by the builder before push, the reviewer's mandatory block, and the fixer during a retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, spec-traceability, adr-003, adr-020]
---

## Purpose

Gate-16 (`hydra-gate-spec-coverage`) already forces every changed method to carry a `@spec openspec/...` tag. But it verifies **presence only** — the target of the tag is never resolved. In practice that lets stale or aspirational anchors ship: authors write `@spec openspec/specs/federation/spec.md#requirement-directory-self-detection` for a requirement that hasn't been added to the spec tree yet, and gate-16 accepts it because the tag exists.

This gate closes the loop by resolving every `@spec` in the diff and failing when:

- The referenced **file** does not exist (path typo, spec deleted, forgot to add the spec change).
- A fragment (`#anchor`) is present but the anchor does not exist inside the target file (renamed requirement, typo in the anchor slug).

`@spec exclude <reason>` tags are ignored (they don't have a resolvable target — the `<reason>` is prose).

## What is in scope

- Every `@spec openspec/...` tag in a file changed by the PR (diff-scoped per ADR-020).
- Tags in PHPDoc `/** @spec ... */` blocks, JSDoc `/** @spec ... */`, and Markdown-inline references (e.g. `[[spec]]`) are all matched.
- The gate runs against the repository root — the target path (`openspec/...`) is resolved relative to the app clone's root.

## The check

```bash
./scripts/run-hydra-gates.sh --scope-to-diff [--base origin/development] [app-dir]
# gate-46 line: [gate-46] spec-anchor-existence: PASS | FAIL — N unresolved anchor(s)
```

Under the hood the gate:

1. Collects `@spec openspec/...` tags from changed `.php`, `.vue`, `.js`, `.ts`, and `.md` files.
2. Ignores tags with `exclude` (`@spec exclude ...`) — those are intentional non-targets.
3. For each remaining tag `openspec/{path}[#{fragment}]`:
   - Resolves `{path}` relative to the app root. When `openspec/changes/{name}/...` no longer exists because the change was **archived**, the gate follows the archive redirect: it indexes `openspec/changes/archive/*` and legacy `openspec/archive/*` directories by their date-stripped name (archiving moves/reshuffles the date token, e.g. `retrofit-2026-04-28-b2b-crossrefs` → `retrofit-b2b-crossrefs-2026-04-28`) and tries every matching archived counterpart, preferring ones carrying the tag's own date token. Tags therefore stay valid across `/opsx-archive` — no repo-wide retag after archiving. Fails only when neither the literal path nor any archived counterpart exists.
   - If `{fragment}` is present and the file is `.md`, the fragment resolves against (kebab-cased, any candidate file):
     - a full heading — `#requirement-foo-bar` matches `## Requirement: Foo Bar`;
     - a heading's colon-suffix — `#foo-bar` also matches `## Requirement: Foo Bar` (tags often omit the prefix);
     - a heading prefix with `-` boundary — `#task-8` matches `### Task 8 — long title` (but never `Task 89`);
     - a task-list item id — `#task-18` matches `- [x] task-18: ...`, `#5.2` (or `#task-5-1`) matches `- [x] 5.2 Add ...`;
     - a positional item — `#task-N` / `#N` matches the Nth top-level checkbox when the file's items carry no ids (reverse-spec retrofit convention).
   - If `{fragment}` is present and the file is `.yaml`/`.json`: looks for a top-level key matching the fragment (best-effort).

Failures list is written to `/tmp/hydra-gate-spec-anchor-existence.log`.

## Fix guidance

Two paths:

1. **The anchor should exist** — add the requirement/section to the spec file in this PR, or in a companion openspec change; then re-run the gate.
2. **The anchor was aspirational** — change the tag to `@spec exclude <reason>` with a concrete reason (e.g. `@spec exclude spec change follows in WOO-N-spec`); this satisfies gate-16 AND gate-46.

Broken anchors that were shipped before this gate landed are grandfathered by ADR-020 diff-scoping — they only block a PR when the file that contains them is otherwise edited.

## Guardrails

- Never resolve a `@spec exclude ...` tag — those don't have a target; treat them as satisfied.
- Never report a file outside the PR diff as a violation — enforcement is diff-scoped per ADR-020.
- Never fail on a legitimate cross-repo anchor (`@spec hydra#NNN`, `@spec repo-slug/... `) — only `openspec/...` targets are file-resolved.

## Related

- Gate-16 (`hydra-gate-spec-coverage`) — presence of the tag.
- ADR-003 §Spec traceability.
- ADR-020 (`gate-scope-to-pr-diff`).
