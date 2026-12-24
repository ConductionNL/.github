---
name: nextcloud-l10n-translate-silently-drops-a-plural
description: "Calling translate(app, singular, plural, count) passes the plural string as the vars argument, which is ignored while %n is still substituted, so the text always renders singular ('2 widget found') and looks translated; use translatePlural"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

2026-10-04, portaliq widget palette: the announced hit count read "2 widget found". The code called `translate(app, 'One widget found', '%n widgets found', count)`. `translate()` takes `(app, text, vars, count)`, so the plural string landed in `vars` and was dropped silently; `%n` was still filled from the count, so the output looked correct at a glance.

The e2e asserted `/\d+ widget/`, which matches both forms, so it passed over the bug the whole time. Fix: `translatePlural(app, singular, plural, count)`, and assert the plural form exactly (`/\d+ widgets found/`).

**How to apply:** grep new code for `translate(` calls with four arguments where the third is a string; assert plurals with a count of at least 2 and the exact plural text.

Related: [[portal-design-programme]]
