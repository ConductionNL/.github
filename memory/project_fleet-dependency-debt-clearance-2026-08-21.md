---
name: fleet-dependency-debt-clearance-2026-08-21
description: "The overnight pass that cleared the fleet's stuck dependency majors and three fleet-wide gate breakages"
metadata:
  node_type: memory
  type: project
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-21T08:35:22.780Z
  hub: hub_programmes
  visibility: public
---

# Fleet dependency-debt clearance — 2026-08-21

Cleared the backlog of stuck dependency majors across the 18-app fleet, plus three gate breakages that were red on `development` and therefore failing whichever PR ran next.

## The pattern behind almost every stuck major

**A dependabot branch tests the bump against code that has since been fixed.** Rebuilding the identical bump on current `development` was the fix in most cases → [[a-stale-dependabot-branch-blames-the-bump]]. Where it was NOT enough, the blocker was almost always a **test double or mock that no longer matched the real module**.

Landed: dialogs 6→7 (hermiq), router 2→3 + `@nextcloud/files` removal + vitest 1→4 (openbuild), vitest 3→4 + stylelint 17 (shillinq), react 18→19 (portaliq), jwt-library 3→4 (doriath), phpcs 3→4 (pipelinq/decidesk/hermiq), llphant 0.9.12→1.0.1 (hermiq).

Closed as genuinely blocked upstream (nc-vue peer ranges): pinia 4 (×5), gridstack 13, Babel 8, webpack-cli 7, TypeScript 7.

## Durable lessons this pass produced

- [[an-esm-only-major-needs-an-explicit-entry-alias]] — directory alias dies, error reads as a missing dependency
- [[a-partial-vi-mock-is-silent-under-cjs-and-fatal-under-esm]] — 253 tests had stopped running
- [[a-coverage-drop-can-be-the-ruler-not-the-tests]] — coverage-v8 v1 counted physical lines, v4 counts executable ones
- [[the-obvious-fix-for-one-gate-breaks-a-passing-one]] — `--write` closed `test:l10n` and opened `test:l10n:parity`

## Fleet-wide gate breakages fixed

All three were red on `development`, where runs are concurrency-cancelled, so they surfaced on unrelated PRs and their authors got blamed → [[the-release-loop-outruns-ci-so-development-is-unverified]].

1. **shillinq `check:manifest`** — `relatedLists` is a dead config key; BudgetScenarioDetail's Modifiers list rendered NOTHING. Also retired a self-retiring gate waiver whose owning PR had merged.
2. **gate-69 page-type-discipline** (NEW, resolves from `.github@main`, absent from vendored `hydra-gates v1.8.2`) — a page-level `widgets[]` on a TYPED page makes CnPageRenderer render a bare CnWidgetGrid instead of the typed component. Hit shillinq (OrderDetail), doriath (Dashboard, 11 widgets), zaakafhandelapp, scholiq.
3. **A real product bug**: `RECURRING_END`/`RECURRING_AMOUNT_CHANGE` budget modifiers computed `0 − 0` for all twelve months — the interface declared a flat month map, the class returned a tagged union, and the FAKE was written from the docblock so the whole suite validated a shape production never produced.

## Open threads

- 🔴 **doriath banners may be silently empty.** #327 merged converting them to `type: "banner"` + `content`, but nc-vue's schema binds `banner` → `props` on the `widgetKey` side and has NO `type === banner` case; `content` is `additionalProperties: true` so no gate can tell. Raised on doriath#327. ⚠️ read from nc-vue 2.8.2 while doriath declares ^2.3.0 — verify before acting.
- **hermiq#359** composer-patches 2 — v2 moves patches to `patches.json` + `patches.lock.json`; failure mode is patches silently not applying, so it needs a corrupt-a-patch must-FAIL control.
- **shillinq#495** — 462 commits behind, `!` breaking refactor, and its only green checks are CodeQL: `Code Quality` has never run on it. Needs a human decision, not a merge.
- **openregister#2634** — eslint taken 5→0 and parity held, but 17 UI strings still need real translations in 36 locales through `docs/l10n-workflow.md`.

## Method notes

- `--admin` merges were gated on **documented parity**: the same failures, with the same counts, on unrelated diffs — never on "it's probably fine".
- shillinq e2e improved 3 failed → 1 failed over the pass; the RECURRING_* fix demonstrably cleared one spec.
- Fleet Playwright state at close: 16/18 apps fully green.
