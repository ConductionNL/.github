---
name: a-red-guard-test-may-mean-the-product-is-wrong
description: "When a learniq guard test went red, the product was wrong (a slug rename left 404 fetches, Reports cards gated school-only without a decision); Ruben ruled that only decided D-rows make a surface school-only"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq #1461, about 2026-10-04.
- Schema slug rename #777 (Assessment to `exam`) left `LessonComposer.vue:627` and `LessonPlayer.vue:766` fetching `'Assessment'`; OpenRegister resolves only uuid, id or `lower(slug)`, so both 404'd silently.
- Three Reports cards (room use, contact hours, enrolment forecast) had gained a `workspace.chosenSegment notIn ["corporate"]` gate no decision asked for. Ruben decided all three show for companies.

**Rule (Ruben):** only the D26/D34 surfaces are school-only; making another surface school-only needs a new D-row plus a spec line.
**Why:** lanes "fixed" red tests by bending them to the code.
**How to apply:** when a guard test is red, check the product behaviour first; change the test only after the product is shown right.

Related: [[renaming-a-schema-slug-has-nine-hiding-places]]
