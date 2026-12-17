---
name: an-empty-page-beats-the-board-structure-on-pixel-diff
description: "The screens pixel-diff percentage scores a nearly empty page BETTER than a page drawing the board's full structure with empty data, so 'no worse than development' misfires when development lacks the structure; layout match wins then (17 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-measurement-errors
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-17T06:54:31.865Z
  visibility: public
---

Screens round 12, 17 Oct 2026, dossiq board DqDagAfsluiten: development rendered only a title and one line ("Je hebt vandaag nog niets geopend"), and scored 6.71%. BLD-Dq-C's branch drew the board's whole structure (breadcrumb, Nog open, Vandaag vastgelegd, Klaar voor vandaag, Uw dag, Hoe dit werkt) with empty day data, and scored 7.96%: worse by number, better by layout. DqNieuweZaak showed the same effect earlier: at layout match, but 20.83 → 27.48 because a shorter dialog sat lower.

**Why:** the percentage counts differing pixels. Blank page area is close to the board's light background, so missing structure costs little; every drawn element that is slightly off in position or in its data costs more.

**How to apply:** the PR timing rule "boards no worse than development" compares numbers only when development already draws the board's structure. When development lacks it (an empty or old-shape page), the measurer's layout verdict decides, and the PR may open with the number gap stated in its body. Ruben's match bar stays "layout match + number" ([[ui-rounds-merge-on-local-green-and-pixel-diff]]); this only governs PR timing. Same family as [[the-instrument-answers-about-something-adjacent]].
