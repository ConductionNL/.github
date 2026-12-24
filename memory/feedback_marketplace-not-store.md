---
name: marketplace-not-store
description: "Ruben 3 Nov 2026 (decision 280): never call it \"Store\" in user-facing text; English \"Marketplace\", Dutch \"Marktplaats\", fleet-wide (specs, boards, UI copy); ids and code names stay"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-03T17:42:27.302Z
  visibility: public
---

Ruben, 3 Nov 2026, after a dossiq board lane found REQ-DSS-006 still saying "Store" where the boards say "Marktplaats": "we should no longer have store, in English it should be marketplace and in Dutch it should be marktplaats."

**Why:** one name for the package/configuration marketplace across the fleet; the boards already use Marktplaats.

**How to apply:** in every spec, board, l10n string, manifest label and doc a user reads, write "Marketplace" (en) / "Marktplaats" (nl), never "Store" / "Winkel". Board ids (PtStore, LpStore, BqStore...), routes, classes and schema names stay as they are (renaming ids breaks links and stored data). Put this in board and spec lane briefs. Related: [[the-drawn-boards-are-the-ui-canon]].
