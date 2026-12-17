---
name: an-empty-in-filter-returns-everything
description: "An empty in: [] filter list drops out of the OpenRegister query string, so the query returns everything unfiltered; give a widget no source while its scope is loading or empty"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq teacher tiles, about 2026-10-01: a widget filtered on `in: <teacher's groups>`; while the scope list was still empty, `in: []` vanished from the query string and the count covered the whole school.

**How to apply:** when the scope is loading or empty, render no source (or an explicit empty state) rather than passing an empty list.

Related: [[a-bare-control-param-is-a-property-filter]]
