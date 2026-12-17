# ADR-037: Modular register & manifest fragments for conflict-free concurrent builds

> **Keeps ADR-037; a second document shared this number until 2026-08-26.**
> [Canonical Requirement Heading Format](adr-038-canonical-req-id-format.md) also claimed `ADR-037` and is now **ADR-038**. This document keeps
> the number because the fleet's citations of "ADR-037" overwhelmingly mean it.
> A pre-2026-08-26 citation reading "ADR-037" may still intend ADR-038 — check the
> surrounding sentence.

## Status

Accepted — 2026-06-02. Pilot: `shillinq`.

## Context

Hydra and the manual hand-off flow build **one OpenSpec change per branch**, then
open a PR. The supervisor and the proactive `spec:too-large` program want to run
**many builds for the same app at once** (e.g. shillinq's ~68-change bookkeeping
suite). Today every change edits the same monolithic files:

- `lib/Settings/{app}_register.json` — the OpenAPI register document (all schemas
  under `components.schemas`, routes under `paths`, declared by `SettingsService`
  and imported via OpenRegister `ConfigurationService::importFromApp`).
- `src/manifest.json` — the single bundled UI manifest (`pages[]` + `menu[]`),
  `import`ed once in `src/main.js`.
- `appinfo/info.xml` (version), `CHANGELOG.md`, `l10n/{nl,en}.json`.

Because N concurrent branches all rewrite these 3-5 files, the 2nd…Nth PR collides
on merge/apply. This serialises same-app builds — the single biggest throughput
limiter for the fleet build program. Nothing in OpenRegister forces this: the
register document is assembled **app-side** before `importFromApp`, so the fix is
per-app and does not touch OR.

## Decision

Each change writes its **own new fragment file** instead of editing a shared
monolith. Disjoint files never conflict, so concurrency is unbounded.

1. **Register** — `SettingsService` loads the monolith, then deep-merges every
   `lib/Settings/register.d/*.json` fragment before `importFromApp`. OpenAPI
   `components.schemas` / `paths` are key-keyed objects, so disjoint fragments
   **union by key**; list arrays concatenate; scalars overwrite. The merged
   fragment signature is folded into the import version (`<ver>+frag.<hash>`) so
   OR's version-gated import re-runs whenever fragments change.
2. **Manifest** — `src/main.js` merges every `src/manifest.d/*.json` fragment
   (`pages`/`menu` concatenated) onto the bundled base via `require.context`.
3. **Version + CHANGELOG** — build branches **do not** edit `appinfo/info.xml` or
   `CHANGELOG.md`. The single version bump per merged change is owned by the apply
   / release step (Hydra applier or `release-*.yml`).
4. **i18n** — additive key insertions usually auto-merge; where they collide, add
   `l10n/source.d/<change>.json` merged into the compiled catalog.

A change adds: `lib/Settings/register.d/<change>.json` (schemas/paths it
introduces), `src/manifest.d/<change>.json` (its pages/menu), and its PHP/Vue/test
files (already disjoint). It edits **no shared file**.

## Consequences

- **+** Unbounded concurrent same-app builds; no merge conflicts on metadata.
- **+** Smaller, reviewable per-change diffs; the monolith stops growing.
- **+** Backward-compatible: the monolith stays as the base; fragments are an
  overlay. Existing schemas need no migration.
- **−** A small per-app enabler (~1 loader edit + 2 fragment dirs + 1 test).
- **−** Two changes declaring the **same** schema name still logically collide
  (last-merged wins) — but that is a genuine spec conflict, not a file conflict,
  and ADR-012 dedup already forbids it.

## Builder convention (Hydra builder + manual hand-off agents)

When a change introduces schemas / routes / pages, **emit fragments**:
`lib/Settings/register.d/<change>.json` and `src/manifest.d/<change>.json`. Do
**not** edit `{app}_register.json`, `src/manifest.json`, `appinfo/info.xml`, or
`CHANGELOG.md`. Grep existing schema names first (ADR-012 dedup).

## Rollout

Pilot on shillinq (the conflict hotspot), then ship the ~20-line enabler scaffold
across apps. Until an app is enabled, fall back to monolith edits + serialised
same-app builds.
