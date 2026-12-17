---
name: lizard-swallows-a-vue-script-after-a-switch-default
description: "Gate 122 / lizard measurement artifacts (two patterns) (1 Nov 2026, shillinq #2145): a `default:` branch in a switch inside a Vue computed makes lizard merge the rest of the script into one unit (220 LOC, McCabe 46 for a 14-line function); a measurement error of our proxy, not of the code"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-measurement-errors
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  visibility: public
---

**What:** in shillinq's PeriodCloseDetail.vue, `stateLabel` had a `switch` with a `default:` branch inside a computed property. lizard (the unit reader behind gate 122) misread it and reported one 220-line, McCabe-46 unit that swallowed the rest of the script block. The real function was 14 lines, McCabe 5. Returning the fallback after the switch instead of in `default:` made lizard measure correctly: Vue McCabe >25 went from 3.20% to 0%, and >10 from 9.89% to 6.69%.

**Why it matters:** a large Vue McCabe or size miss can be a lizard artifact, not real complexity. It is a measurement error of OUR proxy; Sigrid's own parser may not have it, so do not assume the fix moves Sigrid's number.

**How to apply:** before splitting a "huge" Vue unit, open it and check that the unit really is that big. If it is the `default:` artifact, the behaviour-identical rewrite (fallback after the switch) is fine to merge, but report it as a measurement fix, not a complexity gain. Other fleet apps may have the same pattern: grep `default:` inside Vue `computed`/`methods` switches.

Related: [[the-instrument-answers-about-something-adjacent]], [[sig-maintainability-thresholds-and-baseline-2026-10]].

**Second pattern (1 Nov 2026, decidiq #1848):** `gap: seats.size < required,` inside a JS object literal. lizard reads `< required,` as the start of a type argument and folds the next six functions into one 122-LOC, CCN-35 unit. The fix rewrites it as `required > seats.size`. Grep for `< \w+,` inside object literals in .js/.vue files. The same caveat applies: it is a proxy measurement fix, and Sigrid may not have the artifact.
