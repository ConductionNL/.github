---
name: hydra-gate-axe
description: Consume the axe-core violations JSON produced during `run-browser-tests.sh` and fail the pipeline on any serious/critical violation. Catches the WCAG 2.2 AA Success Criteria that only manifest in the rendered DOM — contrast (1.4.3, 1.4.11), landmark structure (1.3.1), ARIA validity (4.1.2), live regions (4.1.3), reading order (1.3.2). Static gates can't see these; axe-core can. Pipes into the same exit-code contract as every other Hydra gate.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag, dynamic]
---

## Purpose

Static gates (img-alt, semantic-controls, nc-input-labels) catch what's visible in the AST. They miss the entire class of issues that only exist once the DOM is rendered with computed styles:

- **Contrast ratios** (WCAG 2.2 AA SC 1.4.3, 1.4.11) — depend on resolved color values from cascaded CSS, including NL Design System theme tokens. Cannot be checked from `.vue` source.
- **Landmark structure** (SC 1.3.1) — was `<main>` rendered? Is there exactly one `<h1>`? Are nested landmarks labelled? Needs the resolved DOM.
- **ARIA validity** (SC 4.1.2) — does the role attribute have allowed children? Are required ARIA properties present? Axe knows the full ARIA spec; regex doesn't.
- **Live regions** (SC 4.1.3) — is `aria-live` actually announced when content changes? Needs runtime observation.
- **Reading order** (SC 1.3.2) — tabindex anomalies, `display: flex` with `order:` rules that reorder visually but not in DOM, etc.

Axe-core is the W3C-recommended, industry-standard automated check that catches all of these. Running it inside the existing `run-browser-tests.sh` step (which already has a Playwright session up) costs almost nothing extra and lifts mechanical coverage from ~3 SCs to ~10 SCs in one move.

## How the gate works

`scripts/run-hydra-gates.sh` stage 20 looks for **`tests/axe/report.json`** at the app's repo root. If present, it parses the file and fails on any violation whose `impact` is `serious` or `critical`. `minor` / `moderate` violations are reported in the log but don't block — they're surfaced for the reviewer's judgment.

If the report file is absent, the gate SKIPs silently — this mirrors gate-4 (composer-audit) which skips when `composer.json` is missing. The gate exists, but only activates once an app's browser-test setup produces the artifact.

## How to produce the report

**Wired-up flow (as of 2026-06-12):** `scripts/run-browser-tests.sh` accepts an `--axe-report PATH` argument. When set, it instructs the in-prompt browser session to inject axe-core, scan every visited page, merge the violations, write the result to a staged file inside the work dir, and copy it to the requested path after the run. JSON shape is validated before the copy so a malformed file can't poison the gate.

To activate the gate in an orchestrator-driven run, pass `--axe-report "${APP_DIR}/tests/axe/report.json"` to `run-browser-tests.sh`. The next `run-hydra-gates.sh` invocation in that app dir will read the file and fail on serious/critical violations.

When `--axe-report` is omitted, the script behaves as it did before — no axe pass, gate 33 silently skips.

The contract: write a JSON file at `tests/axe/report.json` with shape:

```json
{
  "url": "http://localhost:8080/index.php/apps/{appid}/",
  "timestamp": "2026-06-12T13:42:00Z",
  "violations": [
    {
      "id": "color-contrast",
      "impact": "serious",
      "description": "Elements must have sufficient color contrast",
      "helpUrl": "https://dequeuniversity.com/rules/axe/4.10/color-contrast",
      "nodes": [
        { "target": [".filter-input"] }
      ]
    }
  ]
}
```

This is the exact shape `axe.run()` returns under its `violations` key — the simplest implementation is to call `JSON.stringify(await axe.run(...))` and write the result.

### Recommended Playwright wiring (inside run-browser-tests.sh)

Add to the Playwright session after navigating to each main page:

```javascript
// 1. Inject axe-core (CDN OK in dev; vendor it in CI for offline runs)
await page.addScriptTag({
  url: 'https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.12.0/axe.min.js'
});

// 2. Run the WCAG 2.2 AA ruleset
const results = await page.evaluate(async () => {
  return await axe.run(document, {
    runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'],
    resultTypes: ['violations', 'incomplete']
  });
});

// 3. Write to the gate's contract path
const fs = require('fs');
fs.mkdirSync('tests/axe', { recursive: true });
fs.writeFileSync('tests/axe/report.json', JSON.stringify({
  url: page.url(),
  timestamp: new Date().toISOString(),
  violations: results.violations,
  incomplete: results.incomplete
}, null, 2));
```

For multi-page coverage, write `tests/axe/report-{page}.json` per page and merge violations into a single `tests/axe/report.json` at the end of the run. The gate parses one file; the merge is the caller's responsibility.

### Required axe-core version

**axe-core ≥ 4.8** for WCAG 2.2 tag support (`wcag22aa`). The repo's testing skills currently pin 4.9.1 / 4.10.0 — those both include 2.2 coverage. Older versions silently fall back to 2.1 rules.

## What the gate catches

These WCAG 2.2 AA Success Criteria become mechanically enforced once the gate is active:

| SC | Axe rule(s) | What axe catches |
|---|---|---|
| SC 1.3.1 Info and Relationships | `aria-required-children`, `aria-required-parent`, `definition-list`, `dlitem`, `heading-order`, `landmark-*`, `list`, `listitem`, `table-fake-caption`, `td-headers-attr`, `th-has-data-cells` | Heading hierarchy, landmark structure, table semantics, list correctness. |
| SC 1.3.2 Meaningful Sequence | `tabindex` (positive values), `aria-flowto` | Tabindex > 0 reorders, broken flowto. |
| SC 1.4.3 Contrast (Minimum) | `color-contrast` | 4.5:1 normal text, 3:1 large text — the workhorse check. |
| SC 1.4.11 Non-text Contrast | `color-contrast-enhanced` (when at AAA), partial at AA via component checks | UI component / icon contrast against background. |
| SC 2.4.1 Bypass Blocks | `bypass`, `skip-link` | Skip-to-content link present and functional. |
| SC 2.4.2 Page Titled | `document-title` | Page has a non-empty `<title>`. |
| SC 2.4.4 Link Purpose (In Context) | `link-name` | Links have accessible names. |
| SC 2.4.7 Focus Visible | partial — focus styles are checked via computed style | Visible focus indicator on interactive elements (axe-core 4.12+). |
| SC 2.5.8 Target Size (Minimum) — NEW 2.2 | `target-size` | Interactive targets ≥ 24×24 CSS px. |
| SC 4.1.2 Name, Role, Value | `aria-allowed-attr`, `aria-allowed-role`, `aria-required-attr`, `aria-roles`, `aria-valid-attr-value`, `aria-valid-attr`, `button-name`, `input-button-name`, `link-name`, `select-name` | ARIA validity + accessible name on every interactive element. |
| SC 4.1.3 Status Messages | `aria-live` (partial — flags missing live regions on common dynamic patterns) | Toast/notification containers have `aria-live`. |

That's ~10 SCs detected by axe-core under the WCAG 2.2 AA ruleset. Combined with the 3 static gates (img-alt → 1.1.1, semantic-controls → 2.1.1 + 4.1.2, nc-input-labels → 1.3.1 + 4.1.2), mechanical coverage hits ~13 of 49 in-scope SCs — close to the industry-known ~30% automation ceiling.

## Tuning to reduce false positives

axe-core has a small false-positive rate (typically < 1% on well-styled NL Design System apps) but two patterns hit Conduction apps:

1. **`color-contrast` against an `inherit` background** — axe falls back to white, which is wrong inside theme-dark contexts. Vendor the test against a known-light theme + a known-dark theme, not against `auto`.
2. **`landmark-unique`** on multi-app layouts — NC's shell already provides `<nav>` and `<main>`; an app that adds its own `<main>` inside the NC shell trips this. Either remove the duplicate landmark (preferred) or add it to a per-app axe `disableRules` list.

The skill does not maintain a global rule-disable list — exemptions should be per-app and documented in the app's `tests/axe/.axerc.json`.

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `axe-core` runs the report-consumer at gate index 20. [ADR-010](../../openspec/architecture/adr-010-nl-design.md) declares WCAG 2.2 AA as the target; [openspec/architecture/wcag-coverage.md](../../openspec/architecture/wcag-coverage.md) maps the 10+ SCs above to this gate's `axe` column.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when the gate finds no serious/critical violations
- [examples/skip.log](examples/skip.log) — what stdout looks like when `tests/axe/report.json` is absent (no failure, gate is opt-in until the report is wired up)
- [examples/fail.log](examples/fail.log) — what stdout looks like when serious/critical violations exist; per-finding detail is in `/tmp/hydra-gate-axe.log`
- [examples/report.example.json](examples/report.example.json) — the JSON shape the gate consumes (canonical example for axe-core 4.12+ output)
