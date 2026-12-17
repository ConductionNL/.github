---
name: sig-good-code-first-rating-second
description: "SIG programme rule (Ruben 5 Nov 2026) - remove dead and duplicate code first even when the SIG rating estimate dips; fix size/complexity/params in the same touch, never a second pass"
metadata:
  node_type: memory
  type: feedback
  hub: hub_quality-gates-and-ci-verdicts
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-05T11:55:53.865Z
  visibility: public
---

In the SIG maintainability programme, good code comes first and the rating second. Dead code and duplicate code are removed first, across the whole area, even when the estimated SIG rating does not move or drops. When a unit is touched for that work, its size, complexity and parameter problems are fixed in the same change, so no file gets a second pass later.

**Why:** The lever analysis (gate 122 `rate_inputs`/`levers`, .github#911) showed dead-code deletion barely moves the rating (+0.0005), and deleting simple unused Vue components even lowers it, because the bad share is a ratio. I proposed chasing the rating levers. Ruben chose code quality over rating optics, and "no double passes" over a lever-ordered schedule.

**How to apply:** Brief every SIG lane with this order: dead, then duplication, with the other fixes riding along in touched files. Report the rating estimate but do not pick work by it. A PR that lowers the estimate but deletes dead code is still opened. Related: [[sig-maintainability-thresholds-and-baseline-2026-10]].

Also (Ruben 6 Nov): bugs and security holes found along the way are fixed along the way, not only reported. Each fix goes in its own small PR, separate from the refactor, with a test that fails on the old code; access, audit, tenant and personal-data fixes stay held for review. Only a real product decision goes back to Ruben.
