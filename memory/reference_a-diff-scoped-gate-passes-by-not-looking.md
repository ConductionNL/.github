---
name: a-diff-scoped-gate-passes-by-not-looking
description: "gate-55 detail-page-discipline went PASS→FAIL(70) on a refactor because it is diff-scoped — the PASS meant 'no page in scope', and the 70 findings were false positives against the wrong icon registry"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T11:27:27.844Z
  hub: hub_gates-scope-and-baselines
  visibility: public
---

hrmq#115 moved 47 detail pages to `config.widgets`. `gate-55
detail-page-discipline` went **PASS → FAIL — 70 findings**. Both verdicts were
wrong, in opposite directions.

🔴🔥 **The PASS was vacuous.** The gate is diff-scoped (ADR-020): it checks only
detail pages the diff *touches*. The base commit touched none, so it checked
none and printed `PASS`. **A gate that prints PASS for "nothing in scope" is
indistinguishable from one that verified something.** gate-33 gets this right —
it prints `NOT APPLICABLE — …`. 🔑 Before trusting a green gate on a refactor,
ask how many items it actually had in scope.

🔴 **All 70 findings were false.** Rule 8 checks nextcloud-vue's
`CnWidgetGrid/widgetIcons.js` (`DASHBOARD_ICONS`) and asserts an icon "must be
in BOTH to render". But `CnDetailPage` renders a widget's chrome icon with
`<CnIcon :name>`, and `CnIcon` resolves:

```js
_registry[name] || DASHBOARD_ICONS[name] || _registry[fallback] || HelpCircleOutline
```

`_registry` is what `registerIcons()` fills. hrmq registers all 41 flagged
icons, so they resolve at the FIRST branch and `DASHBOARD_ICONS` is never
consulted. **Either registry suffices; the gate demanded both.**

🔑 **Proved by counting the rendered icons, not by reading the gate.** On the
live `EmployeeDetail`, the five icons flagged for that page all rendered
(`account-arrow-right-outline-icon`, `clipboard-account-outline-icon`,
`bullseye-arrow-icon`, `cash-plus-icon`, `swap-horizontal-icon`) and across 65
icons in the grid there were **0 `ViewDashboard` and 0 `HelpCircleOutline`** —
zero fallbacks. A single DOM query settled what the gate's prose could not.

⚠️ Do NOT "fix" a finding like this by editing the 70 values — that destroys
real design intent to satisfy a checker's wrong model. Filed
ConductionNL/.github#521; the gate lives in **`ConductionNL/.github`**
(`hydra-gates/scripts/lib/check_detail_page_discipline.py`), and its icon list
is a HARDCODED MIRROR of the nc-vue registry, so adding icons upstream does not
move the gate.

Related: [[a-body-widget-short-circuits-the-typed-page-component]],
[[quality-gates-cannot-run-vendor-root-owned]], [[patterns]].

- 19-20 Sep 2026, gate-47 on openregister: 8 security-change findings on `492450bab` vanished on the next push without any fix, because that diff touched no `lib/` file. The log said `NOT APPLICABLE ... This is NOT a clean bill of health`, and the dashboard showed green.
- Its `has_test` flag is diff-wide: one PR with no test file flags every security file it touched.
- When a delta gate stops failing, list the old findings from the earlier log and judge each one. Doing that here found `TokenGrantValidator` with no call site (openregister#4004).
