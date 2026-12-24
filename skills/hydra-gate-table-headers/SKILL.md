---
name: hydra-gate-table-headers
description: Every `table` in a Vue template must have at least one `th` with a `scope="col"` / `scope="row"` attribute. Without it, screen readers can't associate data cells with their headers. WCAG 2.2 AA SC 1.3.1 (Info and Relationships). Two failure shapes are reported — th-without-scope (table has `th` but no `scope=`) and table-without-th (data table with no `th` at all). Component wrappers like `CnDataTable` / `NcTable` handle this internally and aren't scanned.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

Native HTML `<table>` elements MUST satisfy:

1. Have at least one `<th>` with `scope="col"` or `scope="row"`.
2. Layout-tables (`<td>` rows only, no `<th>`) are a separate anti-pattern (use CSS grid/flexbox instead) — they fail this gate as `rule=table-without-th`.

## Fix action

```vue
<!-- BEFORE -->
<table>
  <tr><th>Name</th><th>Email</th></tr>
  <tr><td>Alice</td><td>a@x</td></tr>
</table>

<!-- AFTER — explicit scope, optional <thead>/<tbody> -->
<table>
  <caption>{{ t('appid', 'Users') }}</caption>
  <thead>
    <tr><th scope="col">Name</th><th scope="col">Email</th></tr>
  </thead>
  <tbody>
    <tr><td>Alice</td><td>a@x</td></tr>
  </tbody>
</table>
```

**Better**: prefer `<CnDataTable>` (handles a11y, sort, pagination, virtualization — all the things you'd build by hand).

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `table-headers` runs the same check at gate index 43.

## Verification

- [examples/pass.log](examples/pass.log)
- [examples/fail.log](examples/fail.log)
