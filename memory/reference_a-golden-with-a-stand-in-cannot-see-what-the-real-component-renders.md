---
name: a-golden-with-a-stand-in-cannot-see-what-the-real-component-renders
description: "A Vue golden that mocks the shared component with a plain stand-in passes while the real component changes what users see; replacing hand-built tables with CnDataTable cut text at 100 chars, stopped wrapping and added dashes, and six PRs went green"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

2026-11-08, openregister round 10: lanes moved hand-built tables to `CnDataTable`. The golden's stand-in rendered `String(row[key] ?? '')`, so it was green. The real table cuts unslotted text at 100 chars, sets `nowrap`, and shows an em-dash for null. Caught only by a reviewer reading the library source (#7344, #7350); five similar conversions had already merged, because non-access Vue PRs skip review.

**How to apply:** when a refactor swaps hand-written markup for a shared component, the golden proves only the data handed over. Compare against the library's rendering (source or a real mount), and make the stand-in apply the same truncation, or pin the slot and class. Put such a swap in the review filter. Related: [[hub_tests-that-cannot-fail]], [[a-review-filter-keyed-on-words-misses-refactors-of-access-code]].
