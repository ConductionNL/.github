---
name: validatemanifest-refuses-a-dashboard-page-holding-one-full-width-custom-widget
description: "nextcloud-vue's validateManifest rejects a dashboard page whose only content is one full-width body widget that is not a library built-in, as a custom page in disguise (ADR-036), so the most natural first edit in a widget editor fails validation"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: f737b107-b14a-4455-8b30-9acb0adae439.md
  visibility: public
---

Found 2026-09-19 while specifying buildiq's v2 widget placement editor (buildiq#894).

- `validateManifest` (nextcloud-vue, Ajv-compiled against `app-manifest-v2.schema.json` with `additionalProperties: false`) refuses a `type: "dashboard"` page holding exactly ONE full-width `body` widget whose `widgetKey` is not a library built-in. ADR-036 calls that "a custom page in disguise".
- "Add one full-width widget to an empty dashboard" is the first thing a user does in an editor, so an editor that validates on save fails on day one unless it names the way out (another widget, a narrower width, or a `type: "custom"` page).
- Use the exported `resolveSlotColumns` for the `gridX + gridWidth` check; a local `12` disagrees with the validator (`sidebar` is 1 column).
- `CnWidgetGrid`'s `editableBody()` allows drag only in the `body` slot; other slots (`sidebar`, `header-actions`, `footer`, `modal`, `tab:*`) need field-based positioning.
- The validator is precompiled (`validateManifestV2.compiled.js`, gitignored, built by `prebuild -> build:validators`, regenerated on `prepublishOnly`), so a release cannot ship a schema newer than its validator; a local test run needs `pretest` to build it.
- `mergeManifestDelta` keys `widgets[]` by `id`: it cannot express a deletion and cannot target an entry without an `id`, so editors save the whole array.

Related: [[a-nextcloud-dashboard-widget-can-be-registered-under-a-synthetic-service-name]]
