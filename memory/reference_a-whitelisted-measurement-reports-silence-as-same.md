---
name: a-whitelisted-measurement-reports-silence-as-same
description: "COMPDIFF measured only the element classes it was told about (cards, headers, tabs, tables, dialogs, toolbars); chips, buttons, inputs, pills and record cards were never measured, so their obvious differences showed as an empty diff list that read as 'same' (Ruben, 19 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-lies
  visibility: public
---

Screens round 16, 19 Oct 2026. The component-diff tool paired and compared only the element classes its extractor whitelisted. Ruben looked at the team work-distribution board himself and saw what it had missed:
- quick-filter chips: round pills on the board, boxes live;
- the Filter button: white with a count badge on the board, blue live;
- case cards in the card view: a different structure.

None of these appeared on the review page, because the extractor never classified those elements. An empty difference list meant "not checked", and every reader takes it as "no differences".

**How to apply:**
- A comparison tool enumerates every visible leaf element in a region and compares it, rather than working from a list of known component types.
- It reports coverage explicitly: elements it could not pair or classify are listed as "not measured", and that count is shown next to the differences.
- Keep a property-free signal, such as a pixel crop per element, so an unknown kind of difference still surfaces.
- Validate the tool on something a human has already spotted before trusting its silence.

Related: [[the-instrument-answers-about-something-adjacent]], [[screens-judge-components-look-and-feel-not-data]], [[a-measuring-stub-can-be-the-bug-you-chase]].

- The opposite failure, same tool, 19 Oct 2026: COMPDIFF also invented differences. It counted the seven admin tab buttons as header buttons ("8 header buttons on the board, 1 live"), counted the case page's separate toolbar buttons as missing, paired the board's "Bericht" button with the live "Alle zaken" breadcrumb, measured a hidden dialog title, compared icon-only buttons on font, and paired single elements with different names by position. Fixed by pairing only on matching role and accessible name; button-weight findings fell from 355 to 209 elements. Before acting on a headline finding, have a builder check one instance by hand. Also: a whole-page "layout match" judged by eye (39 of 73 on 19 Oct) dropped to 0 of 69 once every widget was measured, so report which instrument a match count comes from.
