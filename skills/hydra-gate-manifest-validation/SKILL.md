---
name: hydra-gate-manifest-validation
description: Validate every PR that touches `src/manifest.json` against the CANONICAL, hydra-vendored app-manifest-v2 schema (`scripts/schemas/app-manifest-v2.schema.json`) — NOT the app's pinned `@conduction/nextcloud-vue` copy. The AppHost blocks (`observability`, `deepLinks`, ADR-040) are validated for-real against the canonical schema regardless of the app's pinned lib version. Apps without a manifest (Tier 0) are silently skipped. Wired into `scripts/run-hydra-gates.sh` as gate 22. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, manifest, frontend, adr-024]
---

## Purpose

`@conduction/nextcloud-vue` ships the app-manifest renderer end-to-end: schema (`src/schemas/app-manifest.schema.json`), loader (`useAppManifest`), validator (`validateManifest`), and the `CnAppRoot` / `CnAppNav` / `CnPageRenderer` chrome. Per ADR-024 (app-manifest fleet-wide adoption) and `openspec/changes/adopt-app-manifest/`, every Conduction app SHOULD ship a `src/manifest.json` validated against the canonical schema. New apps MUST adopt at least Tier 1 from inception.

A schema-violating manifest produces silent runtime failures: the loader fetches the bundled manifest, walks page records that do not match the renderer's expectations, and either renders a blank page or crashes the navigation drawer. Mechanical validation pre-deploy is the cheap fix.

## Canonical-schema source (why vendored, not pinned-lib)

AppHost adopters (ADR-040, 13 apps) add an `observability` block — and some a `deepLinks` block — to `src/manifest.json`. The runtime `ManifestLoader` reads those blocks regardless of the renderer version; the schema is purely a VALIDATION artifact.

The PUBLISHED `@conduction/nextcloud-vue` (beta.111) **predates** the `observability` schema — it only lives on nextcloud-vue `development` (PR #21 added it). The pinned-lib schema is `additionalProperties:false` at the top level and lacks `observability`/`deepLinks`. So validating against the app's pinned copy **fail-opened for every adopter**: either the pinned schema rejected the blocks outright, or the old gate's `require('@conduction/nextcloud-vue/utils/validateManifest')` subpath never resolved and the gate fell straight into `catch → exit(0)`.

The fix mirrors how **OpenRegister vendors its own schema** (`openregister/tests/validate-manifest.js` + `tests/schemas/app-manifest-v2.schema.json`): hydra vendors the canonical schema and validates the AppHost blocks against the contract, not the pinned lib.

- **Vendored schema:** `scripts/schemas/app-manifest-v2.schema.json`, sourced from nextcloud-vue `development` (which carries the PR #21 `observability` definition). It is patched into the **ADR-040 superset**: the metric `source.kind` enum gains `objectSum` (+ a `field` property + `cacheTtl`), `health.cors` is allowed, and a permissive top-level **`deepLinks`** array + `$defs/deepLink` is added (the dev schema did not yet carry `deepLinks`, so it was authored here per ADR-040: `registerSlug`/`schemaSlug`/`urlTemplate` required, extra keys tolerated). A `x-hydra-vendored` provenance block records the source.
- **Additive / superset:** `observability` and `deepLinks` are new OPTIONAL top-level properties. A manifest valid under the published lib schema stays valid; a non-AppHost manifest validates exactly as before.

## Check

The gate lives inline in the `conduction/hydra-gates` runner (Gate 22); the validator is the package's `scripts/lib/check_manifest.js`. Logic:

1. **Skip Tier 0 apps.** If `src/manifest.json` does not exist, the gate does nothing and reports nothing.
2. **Resolve a BASE schema** (first hit wins): the app's own pinned `node_modules/@conduction/nextcloud-vue` copy (so page-level rules match exactly what the app was built against — no page regression), else a sibling `../nextcloud-vue` tree, else the hydra-vendored canonical schema (always present).
3. **Merge the canonical AppHost definitions** (`observability` + `deepLink` `$defs` and the top-level `observability`/`deepLinks` properties) from the vendored schema into the base. This neutralises the pinned schema's `additionalProperties:false` rejection of the blocks AND makes them validatable for-real — without touching any other rule the base already enforced.
4. **Validate with Ajv** (draft 2020-12) against the merged schema. Each error is logged with its schema-path (`at /observability/metrics/0/source/kind: must be equal to one of the allowed values`).
5. **Structural-lint fallback** when Ajv can't be loaded/compiled. It STILL validates the AppHost blocks for-real against the closed ADR-040 enums (health check types `database|filesystem|appEnabled|appConfig|orAvailable`, metric source kinds `tableCount|objectCount|objectSum|appConfig|provider`, metric types `gauge|counter`, deepLink required keys). The gate never fail-opens on the AppHost blocks.

### What "validated for-real" catches

A malformed AppHost block now FAILS the gate instead of fail-opening:

- An unknown health-check `type` (not in the closed enum).
- An unknown metric `source.kind` or metric `type` (not `gauge`/`counter`).
- `additionalProperties` violations inside `observability.health` / `observability.metrics[].source`.
- A `deepLinks` entry missing `registerSlug` / `schemaSlug` / `urlTemplate`.

### Verification

`scripts/lib/test_check_manifest.sh` proves the 3-way contract (fixtures under `scripts/test-fixtures/manifest-validation/`), on both the Ajv path and the structural-lint fallback:

- `valid-apphost.manifest.json` → **PASS** (valid `observability` + `deepLinks`, validated for-real).
- `malformed-apphost.manifest.json` → **FAIL** (unknown check type / metric kind, missing deepLink key).
- `non-apphost.manifest.json` → **PASS** (no AppHost blocks — unaffected).

### Diff-scope behavior

Per ADR-020, when `--scope-to-diff` is set and the PR did NOT touch `src/manifest.json`, the gate runs informationally (PASS). When the PR did touch it, full validation runs regardless.

## Fix recipe

A FAIL from gate 22 means the manifest violates the schema. Common shapes:

- Missing required field. `version`, `menu`, `pages` are all required per the schema. Add the missing field.
- Unknown `type`. `pages[].type` must be one of the closed enum (`index`, `detail`, `dashboard`, `custom`, `logs`, `settings`, `chat`, `files`). Adding a new type requires a library-side openspec change in nextcloud-vue.
- `config` shape mismatch per `type`. `index` consumes `{register, schema, columns}`; `dashboard` consumes `{widgets, layout}`; `detail` consumes `{register, schema}`; `custom` consumes `{component}` + arbitrary props.
- Malformed `observability` (ADR-040). A health-check `type` not in `database|filesystem|appEnabled|appConfig|orAvailable`, or a metric `source.kind` not in `tableCount|objectCount|objectSum|appConfig|provider`, or a metric `type` not `gauge|counter`. Use a kind/type from the canonical schema (`scripts/schemas/app-manifest-v2.schema.json`); adding a new kind requires updating the vendored schema + the structural-lint enum mirror in `scripts/lib/check_manifest.js`.
- Malformed `deepLinks` (ADR-040). Each entry MUST carry `registerSlug`, `schemaSlug`, `urlTemplate`.
- Dependency-policy violation. launchpad and nldesign MUST NOT list `openregister` in `manifest.dependencies`. All other apps SHOULD list every cross-app dependency they need installed at runtime. See `feedback_launchpad-no-or-dependency.md`.

After fixing the manifest, re-run the gate validator locally to verify before pushing:

```bash
node hydra/scripts/lib/check_manifest.js src/manifest.json
```

## Reviewer responsibility

This gate is mechanical, but reviewers still must verify the dependency list against the app's actual runtime requirements, not against arbitrary architectural wishes. A manifest can pass schema validation while still misdeclaring its dependencies.

## See also

- ADR-040 — declarative observability — defines the `observability` block + the deep-link descriptors
- ADR-036 — universal widget manifest (v2); supersedes ADR-024 (app-manifest fleet-wide adoption)
- `scripts/schemas/app-manifest-v2.schema.json` — the **hydra-vendored canonical schema** (ADR-040 superset) the gate validates against
- `scripts/lib/check_manifest.js` — the gate-22 validator (merge-AppHost-blocks + Ajv + structural-lint fallback)
- `scripts/lib/test_check_manifest.sh` + `scripts/test-fixtures/manifest-validation/` — the 3-way verification
- `openregister/tests/validate-manifest.js` — the OpenRegister schema-vendoring precedent this mirrors
- `openspec/changes/adopt-app-manifest/` — the coordination spec
