---
name: facet-composition-multiplies-page-queries
description: Composing facets onto a detail page turns one page load into one object-list query PER WIDGET — 16-18 each on decidesk's hubs; it surfaces as e2e timeouts, not as a failing test
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

# Facet composition multiplies per-page queries (16–18 per detail page)

2026-08-19, decidesk Back to Six waves 2–3. Moving relocated nav entries
into detail-page facets (the ADR-004 Rule 3 "authoring in context" model)
left the hubs at **MeetingDetail 18, DecisionDetail 17,
GovernanceBodyDetail 16 widgets** — and each `object-list` widget issues
its own OpenRegister query on page load.

**How it showed up:** not as a failing assertion. As e2e *timeouts* on a
loaded box, with the `nextcloud` container pegged at **527% CPU** while
Playwright waited. The tests that failed were pre-existing ones on other
pages — the cost is instance-wide, not per-test.

**Lessons:**
- A composition decision is also a performance decision. Widgets are cheap
  to declare and expensive to render; the manifest gives no back-pressure.
- Timeouts under load are NOT evidence of a code defect, and passes under
  load are not evidence of correctness — re-run on a quiet box before
  concluding anything (load average 132 was in play here).
- The fix belongs in the library, not per-app: below-the-fold widgets
  should lazy-load on reveal. Tracked in decidesk's `ux-debt-rendering`
  blocked-items list; related upstream bug ConductionNL/nextcloud-vue#703
  (unbounded `_facets=extend` fetch that hangs and wedges the loading flag).
- Cheap instrument: count `config.widgets` per `type:"detail"` page in
  `src/manifest.json` before and after a composition change.

See [[decidesk-back-to-six]].

## A `type: "data"` widget's declared title renders NOWHERE as its heading

2026-08-20, verified live on two different pages. A manifest widget
declared `{"type":"data","title":"Goal"}` renders its card heading as the
generic literal **"Data"**, never "Goal". Confirmed non-goal-specific:
`GovernanceBodyDetail`'s `body-data` widget declares title "Body details"
and also renders "Data".

The declared title does surface — but as the page-level kicker/eyebrow
above the record name (`data-testid="cn-detail-page-type-eyebrow"`), not
as the card heading.

Consequence for tests and for anyone reading a manifest: asserting
`getByRole('heading', {name: <declared title>})` fails on a page that is
rendering perfectly. Assert on `"Data"`, or on the eyebrow testid.
Another instance of "a documented slot can render nowhere".
