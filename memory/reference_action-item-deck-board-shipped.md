---
name: action-item-deck-board-shipped
description: action-item-deck-board implemented (real Deck via OR leaf) + OR getDefault bug fix; live-verified; pushes pending Codeberg 504
metadata:
  node_type: memory
  type: project
  originSessionId: ae0cf3a4-034c-44bf-a690-aa6f82212036
  hub: hub_history
  visibility: public
---

action-item-deck-board (decidesk) — action items projected onto **real Nextcloud Deck cards** via the
OR Deck leaf HTTP API. Built + live-verified on :8080 (2026-06-23). Approach: frontend projection (no
cross-app server coupling), idempotent via a `deckCardId` written back onto the VTODO (rides the
X-OPENREGISTER-DATA fields blob through `ActionItemWriter::update`, surfaces on the read projection).

Files (decidesk, commit `a0bf6c93` on branch `feature/action-item-deck-board-design-refine`, PR #92):
- `src/services/deckProjection.js` — `resolveTarget()` (schema sticky default board → else first board
  with status-named stacks), `projectActionItems()` (POST `.../deck/new` per VTODO, status→stack,
  idempotent), `statusToLane()`. 11 vitest tests (`tests/vitest/deckProjection.spec.js`).
- `src/components/tabs/ActionItemDeckBoard.vue` — open/in-progress/done lanes, Project-to-Deck action,
  per-card status-move → `updateActionItem` PUT (authoritative), full CRUD parity (add/edit/delete).
- `src/components/tabs/ActionItemsSurface.vue` — board when Deck enabled (probes `.../deck/boards`),
  else falls back to existing `DecisionActionItemsTab` table.
- Wired into DecisionDetail action-items tab (manifest.json page id `DecisionDetail` route
  `/decisions/:id`, sidebarTabs[actionItems] → `ActionItemsSurface`; registry.js). info.xml → 0.3.3.

OR Deck routes: list `GET .../objects/{reg}/{schema}/{id}/deck`, create `POST .../deck/new`, boards
`GET /api/integrations/deck/boards`, stacks `.../boards/{id}/stacks`, sticky default GET/PUT
`/api/integrations/deck/default/{schema}`. Leaf links cards to the OR **object** (DeckLink table); it
can list/create boards' stacks but CANNOT create boards or stacks, and has NO card-move endpoint.

**v1 limits (documented):** an already-linked card is NOT physically re-stacked on status change (no
leaf move endpoint) — VTODO + in-app board stay correct; no Deck→VTODO back-sync.

Pre-existing OR bug fixed: `DeckLinksController::getDefault()` called nonexistent
`SettingsService::getDeckDefaultBoard()` → 500 on every GET; now calls `getDeckDefault()` + returns
`{boardId:null,stackId:null}` when unset. (openregister commit `b8eb645cf` branch
`fix/deck-getdefault-method`).

**Pushed/open (2026-06-24):** decidesk PR#92 (branch `feature/action-item-deck-board-design-refine`,
commit `a0bf6c93`) + openregister PR#207 (branch `fix/deck-getdefault-method`, commit `b8eb645cf`),
both targeting `development`. Known unrelated pre-existing error on the decision detail:
`metadataSource` reads `@self` of undefined (bundled nc-vue/OR generic-detail metadata computed) — not
from this feature. Sibling change `action-item-vtodo-migration` remains DEFERRED (validated, not built).
