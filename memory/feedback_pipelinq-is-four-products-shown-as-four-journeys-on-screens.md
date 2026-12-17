---
name: pipelinq-is-four-products-shown-as-four-journeys-on-screens
description: "Ruben 17 Oct 2026: pipelinq serves four use cases (customer contact, acquisition, point of sale for hairdressers and hotels, marketing) and /screens shows them as separate journey rows, like portaliq's."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Ruben: "For pipelinq we have different use cases and we should separate them in different journeys on identity.conduction.nl/screens like we did for portaliq: Customer Contact System, Acquisitions system, Point of sale (hairdressers, hotel etc), Marketing system."
Done in design-system #260 (17 Oct 2026): five rows replace the single pipelinq row: klantcontact (telefoon, balie, tickets; 26), acquisitie (lead tot contract; 19), kassa en boekingen (kapper, hotel, winkel; 18), marketing (campagnes, nieuwsbrieven; 16), gedeeld en beheer (14). Board ids unchanged, so links and build-status badges keep working. Placement calls to revisit: dashboard under klantcontact, organisations under acquisitie, services/resources and loyalty under kassa. Nine newer pipelinq boards in the "more screens (8 Oct)" row wait for design-system PR #194.
**Why:** pipelinq is pitched as four products to different buyers; one mixed row hides that.
**How to apply:** rows live in design-system `screens-src/zuiddrecht/rows1.json` / `rows2.json` with the app map in `build.py` (screens.json is generated). Place new pipelinq boards in the journey row of their use case, and keep that split in pipelinq docs and positioning.

Related: [[the-drawn-boards-are-the-ui-canon]] [[screens-board-look-round6]]
