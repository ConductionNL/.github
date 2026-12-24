---
name: hydra-gate-visual-coverage
description: Enforce a visual-regression proof on every NEW page/view component. A Vue page ADDED in a PR (a .vue under src/views/|src/pages/, or a manifest type:"page" component whose file was added) must have a visual-regression spec/baseline (tests/e2e/visual/*) OR an e2e workflow test referencing it, OR carry a reason-bearing `@visual exclude {reason}`. Diff-scoped per ADR-020 so untouched legacy pages never block a PR. Gate-26 in run-hydra-gates.sh.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, visual-regression, playwright, adr-020, adr-008]
---

## Purpose

A brand-new screen ships pixels no baseline has ever seen. Without a visual-regression proof, a later CSS/layout/markup change can silently break that screen and nothing fails. This gate enforces that **going forward, mechanically**: every new page/view component ADDED in a PR must have a visual baseline (or a structural e2e spec that drives it), OR an explicit, reason-bearing `@visual exclude <reason>` waiver.

Gate-26 is the **visual-layer** companion to gate-19 (`check_e2e_coverage.py` — behavioural e2e per scenario) and gate-25 (`check_contract_coverage.py` — API contract). Behavioural e2e proves the page *works*; visual coverage proves it *looks right and stays that way*. A new screen cannot reach `development` without one of: a pixel/structural baseline, a driving e2e test, or an audited waiver.

Untouched legacy pages in unchanged files are never flagged (ADR-020 — gates scope to the PR diff).

## What is in scope

A page is flagged only when it is **ADDED** in the diff (git status `A`) and is one of:

- A `.vue` file added under `src/views/` or `src/pages/` (the two conventional page-host directories), OR
- A `.vue` component referenced as a manifest `"type": "page"` entry in `src/manifest.json` whose `component` file is itself an ADDED file in the diff.

**Not in scope** (never flagged):

- Pre-existing pages (untouched legacy debt).
- Re-pointing an existing manifest `type:"page"` entry at an existing component (the component file is not in the ADDED set).
- Leaf/widget/modal/dialog components, list rows, form fields — only top-level page/view hosts are gated. (Use `src/views/`|`src/pages/` placement, or a manifest `type:"page"` entry, to mark a component as a page.)

## What counts as coverage

An in-scope page is covered when **any** of:

1. **Visual-regression baseline / spec** — a file under `tests/e2e/visual/**` references the component (by its file stem, its manifest page id, or a `toHaveScreenshot` / `toMatchSnapshot` baseline `*.png` named after it). This is the preferred form.
2. **e2e workflow test** — any test under `tests/e2e/**` references the component file, its stem, or its page id (drives the page in a browser).
3. **`@visual exclude <reason>`** — a reason-bearing marker inside the `.vue` file (an HTML comment `<!-- @visual exclude ... -->` or a code comment).

## The compliant markers

A visual-regression spec (preferred):

```ts
// tests/e2e/visual/widget-board.spec.ts
import { test, expect } from '@playwright/test';

test('WidgetBoard visual baseline', async ({ page }) => {
  await page.goto('/index.php/apps/myapp/#/widgets');
  await expect(page).toHaveScreenshot('WidgetBoard.png');
});
```

Or, when the page genuinely should not have a visual baseline:

```html
<!-- @visual exclude experimental screen behind feature flag, baseline deferred -->
<template>
  <div class="experiment-page"> ... </div>
</template>
```

**`@visual exclude` requires a reason.** A bare `@visual exclude` (no text) is NOT compliant — it is flagged exactly like a missing baseline, so deliberate waivers stay auditable.

## Check

Run via the shared script (diff-scoped automatically):

```bash
./scripts/run-hydra-gates.sh [--scope-to-diff] [--base origin/development] [app-dir]
# gate-26 line: [gate-26] visual-coverage: PASS | FAIL — N new page component(s) ...
```

Direct invocation:

```bash
# Gate mode (diff-scoped, exit code = uncovered-page count):
HYDRA_GATE_BASE_REF=origin/development python3 scripts/lib/check_visual_coverage.py [app-dir]

# Report mode (lists every new page + its coverage state as JSON, exits 0):
python3 scripts/lib/check_visual_coverage.py [app-dir] --mode report
```

## Fix action

For each flagged page component:

1. **Add a visual-regression spec.** Create `tests/e2e/visual/<page-stem>.spec.ts` that navigates to the page and calls `await expect(page).toHaveScreenshot('<Stem>.png')`. Commit the generated baseline PNG under `tests/e2e/visual/`. The gate matches on the component stem / page id, so naming the baseline after the component is sufficient.
2. **Or reference it from an existing e2e test.** If a behavioural e2e spec under `tests/e2e/**` already drives the page, make sure it names the component (file, stem, or manifest id) so the gate can see the linkage.
3. **Not visually-testable yet?** Add `<!-- @visual exclude <reason> -->` inside the `.vue` file with a concrete reason (`experimental screen behind feature flag`, `redirect-only shell with no rendered surface`, `deprecated-pending-removal`). Never a bare `@visual exclude`.

This is a **bounded, mechanical fix** — always in-scope for the builder and reviewer. Do not emit a verdict with `gate-26 visual-coverage: FAIL` still present.

## Known pitfalls

- Only **page-level** hosts are gated, detected by placement (`src/views/`|`src/pages/`) or a manifest `type:"page"` entry. A new page placed elsewhere (e.g. `src/components/`) is only caught when it is wired as a manifest `type:"page"` component — otherwise add it under the conventional page dir so the gate (and humans) recognise it as a page.
- A PNG baseline is matched by **filename**, not bytes — name it after the component stem (`WidgetBoard.png`) or page id so the gate links it.
- The gate is **diff-scoped to ADDED files**: editing an existing page never trips it. It is a floor for new screens, not a regression sweep of the whole app — the visual baselines themselves catch regressions on existing pages at e2e run time.
- A manifest page's component path may be a bare name (`"Dashboard"`), a relative path (`"views/Dashboard.vue"`), or a full path — the gate resolves all three against `src/**`. If resolution fails (component not on disk), the manifest entry is skipped.

## ADR references

- **ADR-020** — gates scope to the PR diff, not the whole repo.
- **ADR-008** — testing layers (Playwright for UI; visual regression is the pixel/structural layer of the e2e suite).
- Companion gates: `hydra-gate-e2e-coverage` (gate-19, behavioural UI), `hydra-gate-contract-coverage` (gate-25, API contract).
