---
name: verify-the-premise-before-hunting-the-cause
description: "I eliminated twelve hypotheses across two sessions for a bug that did not exist — the five \"broken\" pages all rendered; four inversions were the tell I misread."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-20T12:49:57.500Z
  hub: hub_ci-probe-design
  visibility: public
---

# I HUNTED THE CAUSE OF SOMETHING THAT WASN'T HAPPENING

shillinq #924: *"Five manifest pages render no index surface at all."* Across two
sessions I eliminated **twelve** hypotheses with controls — duplicate routes,
dangling `detailRoute`, register mismatch, seed presence, column/property
mismatch, visibility, manifest shape, nav presence, data volume, schema
resolution, page-config diff, schema-name case.

Then I opened the pages. **All five render.** Four show populated tables
(20 of 155, 20 of 128, 2 of 2, 4 of 4); the fifth shows a correct
**"No items found"** empty state because that schema has zero objects — which is
a rendered surface, not an absent one.

One navigation would have ended it. I did the elimination instead. Twice.

## The signal I misread: FOUR INVERSIONS

Every so often a hypothesis came back *backwards* — the control was worse than
the subject:

- dangling `detailRoute`: **0/4** failing pages, **3/94** working pages
- columns absent from schema: **0/5** failing pages, **16/101** working pages
- seed-defined properties: failing `Account` had 10, working `BankConnection` 0
- data volume: working page had 0 objects, failing page had 155

I logged each as "eliminated, interesting" and moved to the next hypothesis.

🔑 **When your controls keep behaving worse than your subjects, the subject/control
split is wrong.** One inversion is a surprise; four is a statement that the two
groups are not different, i.e. that the failing set was never failing.

## How the false report survived — I reproduced it myself

Navigating to `…/apps/shillinq/#/chart-of-accounts` leaves you on the dashboard:
URL bar shows the route, content shows the default page. It looks *exactly* like
"resolves but renders nothing." The app routes in **history mode**
(`/apps/shillinq/chart-of-accounts`, no `#`), so a hash deep link never matches
and the app falls back.

I made that exact mistake mid-investigation and briefly wrote it down as a
finding before catching it — which is also the evidence for how the issue was
filed in the first place. Related: [[flow-editor-consolidation-2026-08-19]]
(deep links need the in-app route helper).

## Two vacuous checks that survived inside this same investigation

- *"All five schemas resolve — HTTP 200."* Asserts the absence of an error, not
  the presence of a schema. A list endpoint returns 200 with an empty body. The
  real check compares the returned **property set**.
- *"All five routes return 200."* Meaningless against an SPA — the same shell is
  served for every path, including nonsense ones. I ran this **after** writing
  the warning about the first one.

Both are [[check-for-the-expected-value-not-the-absent-one]] — the same defect as
the issue itself.

## The rule

**Reproduce the reported symptom before generating a single hypothesis about its
cause.** State the reproduction concretely: exact URL, and whether it was reached
by in-app navigation or a pasted address. A bug report is a *claim*, and a claim
is not evidence — my own included.

And keep the control honest: a probe that fails its own control is a broken
probe, not a finding ([[a-gate-that-supplies-the-condition-it-tests]]). On this
issue that check caught me twice and prevented two false filings; what it could
not catch was that the whole premise was unverified.
