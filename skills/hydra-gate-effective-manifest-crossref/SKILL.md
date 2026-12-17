---
name: hydra-gate-effective-manifest-crossref
description: Build every manifest-shipping app's EFFECTIVE manifest (base `src/manifest.json` + `src/manifest.d/*.json` fragments (ADR-037) + `src/menu-layout.json` (ADR-044)) exactly as the lib bootstrap does, validate the RESULT against the canonical hydra-vendored v2 schema, and enforce the cross-reference joins JSON Schema cannot express — menu-route → page-id, open-page action targets, register/schema slug resolution against `lib/Settings/*register*.json`, deepLink route correspondence, and the ADR-044 no-functionality-loss removals invariant. Wired into `scripts/run-hydra-gates.sh` as gate 30. Diff-scoped per ADR-020 on the manifest input paths; fail-closed when a helper or Ajv is unresolvable. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, manifest, frontend, adr-037, adr-044, cross-reference]
---

## Purpose

Gate-22 (`manifest-validation`) validates ONLY an app's base `src/manifest.json`. The layer that assembles the manifest the user actually sees — base + `src/manifest.d/*.json` fragments (ADR-037 modular config) + `src/menu-layout.json` relocations/removals/settingsSection (ADR-044 menu architecture) — was validated nowhere: shillinq ships 75+ fragments gate-22 never looks at.

Worse, cross-reference breakage ships silently because JSON Schema cannot express joins. The 2026-07-06 live e2e found zaakafhandelapp detail pages firing five OpenRegister 404s: manifest widgets referenced `besluit`/`resultaat` schemas that no register declaration provides, and two widgets rendered raw "Request failed with status code 404" text to end users.

Gate 30 closes both failure classes (2026-07-06 manifest audit, item 19).

## Check

The gate lives inline in the `conduction/hydra-gates` runner (Gate 30, identifier `effective-manifest-crossref`) — hydra's `scripts/run-hydra-gates.sh` only delegates to it. Three stages:

1. **Assembly** — `scripts/lib/build_effective_manifest.js`, the hydra-VENDORED `buildManifest(base, fragments, menuLayout)` pipeline (sync-noted to `nextcloud-vue/src/utils/buildManifest.js`): fragments merge in ascending filename order, pages replace-by-id, menu items keyed-merge (first scalar definition wins, children unioned), then menu-layout applies relocations → removals → settingsSection. Missing `manifest.d/` / `menu-layout.json` are absent inputs (effective == base), not errors. Vendored — never the app's pinned lib copy — so one deterministic merge generation applies fleet-wide (the fleet's pinned lib spans beta.30…beta.146).
2. **Structural validation of the ASSEMBLED manifest** — the result is written to a mktemp path and pushed through the unchanged gate-22 validator `scripts/lib/check_manifest.js` (canonical schema + grid-arithmetic/dashboard semantic checks). A fragment-introduced violation fails even when the base alone validates.
3. **Cross-reference checks** — `scripts/lib/check_manifest_crossref.js`:
   - **menu-route** — every `menu[].route` / `children[].route` (any depth) must resolve to a `pages[].id` or `pages[].route`. FAIL on miss.
   - **action-target** — `type:"open-page"` actions (page-level, object-table row actions, header actionItems) must target an existing page. FAIL on miss. `type:"open-modal"` targets live in the app component registry (app code the gate cannot statically parse) → WARN, never a false FAIL.
   - **slug-resolution** — every literal `(register, schema)` pair in the manifest (page `config.register`/`config.schema`, widget `source`/`dataSource` blocks, the detail-widget `content.{register,schema}` shape, `summaryAggregates`, and `deepLinks[].registerSlug`/`schemaSlug`) must resolve against the schema slugs unioned from `lib/Settings/*register*.json` + `lib/Settings/register.d/*.json`. FAIL when a register JSON exists in-repo and the reference is unresolved (the zaakafhandelapp class); WARN when no register JSON is present (runtime-bound registers) or when the referenced register is not declared by this app (cross-app register — its schema set is not statically knowable). Runtime sentinels (`@resolve:*`, `@workspace.*`, `{tokens}`) are skipped, not checked.
   - **deeplink-route** — each `deepLinks[].urlTemplate` must correspond to a routable page: some `pages[].route`, after stripping `:param` segments, is a path-prefix (on a segment boundary) of the urlTemplate after normalization (strip scheme+host, a leading `/apps/<appid>` mount, and a hash-router `#/` marker — both `/besluiten/{id}` and `/apps/decidesk/#/meetings/{uuid}` forms resolve) and after stripping `{param}` segments. FAIL on miss.
   - **removals-invariant (ADR-044 no-functionality-loss)** — every id in `menu-layout.json#removals` must, after assembly, leave its route reachable via another surviving menu entry. Removals retire duplicate nav entries, never routes. FAIL on an orphaned route; a stale removal id (matches nothing) is a WARN.

### Report shape

Mirrors gate-22: on findings, ONE machine-parseable per-file JSON line on stdout (`{"file": …, "schemaVersion": "v2-effective", "findings": [{path, check, severity, message}]}`), then always the JSON summary line (`{"status": "passed"|"failed", "checked": 1, "failed": 0|1}`) — every stdout line valid JSON. Human diagnostics on stderr as `at <path>: <message>` (FAIL) / `at <path>: WARN <message>` (warn). WARN findings never set the failure exit code; the gate surfaces the WARN count on stdout even on a pass.

### Diff-scope behavior (ADR-020)

With `--scope-to-diff`, the gate runs its checks only when the PR touches `src/manifest.json`, `src/manifest.d/**`, `src/menu-layout.json`, or `lib/Settings/*register*.json`; otherwise it PASSes informationally without assembling anything. Full runs (builder, fleet sweep) always run. Apps without `src/manifest.json` (Tier 0) are skipped silently.

### Fail-closed posture

Copying the `scripts/fleet-manifest-sweep.sh` guard: a missing vendored helper (`build_effective_manifest.js`, `check_manifest_crossref.js`, `check_manifest.js`), an unresolvable Ajv, or a failed mktemp handoff FAILs the gate — it never passes silently on broken tooling.

### Verification

Two self-tests (fixtures under `scripts/test-fixtures/effective-manifest/`):

- `node scripts/lib/test_build_effective_manifest.js` — pins the vendored merge semantics (fragment order, replace-by-id, keyed menu merge, relocations, removals, settingsSection). If the lib's `buildManifest` changes, this is where the port catches up.
- `node scripts/lib/test_check_manifest_crossref.js` — `good/` assembles, validates, and cross-resolves (exit 0, one open-modal WARN, warns never fail); `broken/` fails with exactly one error per seeded defect class (dangling menu route, open-page → missing page, the zaakafhandelapp-shaped missing-schema widget reference, unroutable deepLink, removals-orphaned route) plus the fragment-introduced `layout[]` structural violation caught only in the ASSEMBLED manifest.

## Fix recipe

A FAIL from gate 30 names the check class in `/tmp/hydra-gate-effective-manifest-crossref.log`:

- **structural violation(s) in the ASSEMBLED manifest** — a fragment (or the fragment×base merge) produced a schema-invalid page. Reproduce locally: `node hydra/scripts/lib/build_effective_manifest.js --app-dir . --out /tmp/eff.json && node hydra/scripts/lib/check_manifest.js /tmp/eff.json`. Fix the fragment, not the base.
- **menu-route** — the menu entry's `route` names no page. Fix the route to an existing `pages[].id`, or add the missing page (usually in the same fragment that added the menu entry).
- **action-target** — point the `open-page` action's `target` at an existing page id.
- **slug-resolution** — the zaakafhandelapp class: either declare the missing schema in `lib/Settings/*register*.json` (the app really uses it) or remove/repoint the widget reference (it was copy-pasted from an archetype). Do NOT silence it by deleting the register JSON — that only degrades every reference to WARN and hides real breakage.
- **deeplink-route** — add the page whose route covers the urlTemplate prefix, or fix the urlTemplate.
- **removals-invariant** — the removal orphans a route (ADR-044 violation). Keep one nav entry per route: relocate instead of remove, or re-add a surviving entry with that route before retiring the duplicate.

Re-run locally before pushing:

```bash
node hydra/scripts/lib/build_effective_manifest.js --app-dir . --out /tmp/eff.json \
  && node hydra/scripts/lib/check_manifest.js /tmp/eff.json \
  && node hydra/scripts/lib/check_manifest_crossref.js --app-dir . --manifest /tmp/eff.json
```

## Reviewer responsibility

The gate is mechanical. Reviewers still must judge whether a WARN is masking real breakage — a runtime-bound app (no register JSON) with an unresolvable widget reference will 404 at runtime exactly like zaakafhandelapp did; the gate just cannot prove it statically.

## See also

- ADR-044 — menu architecture — the relocations/removals layer + the no-functionality-loss rule this gate enforces
- ADR-037 — modular config fragments — the `manifest.d/*.json` layer this gate assembles
- ADR-020 — gate scope is the PR diff — the trigger-path scoping
- ADR-036 / ADR-040 — the manifest-v2 + AppHost surface validated by the reused `check_manifest.js`
- `scripts/lib/build_effective_manifest.js` — the vendored buildManifest pipeline (sync note points at `nextcloud-vue/src/utils/buildManifest.js`)
- `scripts/lib/check_manifest_crossref.js` — the cross-reference checker + removals invariant
- `.claude/skills/hydra-gate-manifest-validation/SKILL.md` — the sibling gate-22 skill (base manifest, canonical schema)
- `openspec/changes/gate-30-effective-manifest-crossref/` — the coordination spec
