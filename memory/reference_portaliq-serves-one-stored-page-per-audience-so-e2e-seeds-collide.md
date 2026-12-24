---
name: portaliq-serves-one-stored-page-per-audience-so-e2e-seeds-collide
description: "portaliq's provider serves ONE active portalPage row per audience (sorted by id, first wins, warning 'multiple active portalPage objects'), so an earlier e2e run's leftover row replaced the running spec's own page; isolate each spec on its own audience"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

2026-10-04, portaliq components e2e on :8090. The hidden-page spec failed because the menu showed another run's group id. It was not leftover data being displayed and not the menu:

- `PortalContributionProvider::getContribution()` picks **one** active `portalPage` row per audience: sort by row id, take the first, log "multiple active portalPage objects for one audience, picking the first, not merging". An older run's row won and the running spec's own seeded page was never served. Two sibling specs seeding at the same moment collide the same way.
- Cleanup cannot fix it (a spec cannot remove rows it did not create). Fix (portaliq#1150): each spec seeds and signs in on its own audience, `<base>-live-<stamp>` / `<base>-switch-<stamp>`; the provider derives its audiences from the rows, so no leftover can win. The spec now reads and names the served contribution before asserting the menu.

**How to apply:** for any "one active X per key" store, give every e2e run its own key rather than relying on cleanup, and assert which record was served before asserting what it renders.

Related: [[portal-design-programme]] [[portaliq-dev-login-mints-low-trust-so-guardian-pages-vanish]]
