---
name: i-asked-for-a-subset-and-then-reasoned-about-the-whole
description: "the unifying shape behind a day of wrong measurements: a narrowed view renders identically to a complete one and never announces the narrowing"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-probe-design
  visibility: public
---

🔴🔥**A NARROWED VIEW RENDERS IDENTICALLY TO A COMPLETE ONE AND DOES NOT
ANNOUNCE THE NARROWING.** An agent queried
`.steps[] | select(.conclusion != "success")`, got a failure then a skip, and
read the skip's position **in that filtered output** as its position in the job.
Its own summary is the portable form:

> **I asked for a subset and then reasoned about the whole.**

🔑 **The habit that avoids it, and it is cheap: when POSITION or COUNT matters,
fetch unfiltered and filter in the reading, not in the query.**

## Every wrong measurement on 2026-09-09 was this shape

| instance | the narrowing nobody saw |
|---|---|
| a gate's false-positive rate "measured on the fleet" | measured on ONE repo, which could not exhibit the class → [[the-denominator-is-the-thing-you-get-wrong-not-the-measurement]] |
| a suppression rule accepting a stale name | scoped to the whole FILE, so a comment vouched for a binding elsewhere in it |
| `composer test:all` exit 0 | the strictness flags need a coverage driver; the check could not fire |
| `SUITES_EXIT=124` read as "in progress" | `timeout` had killed the run |
| "the job does not exist" | asked before the run COMPLETED; a not-yet-started job is absent from the jobs list too |
| a red aggregate counted as a finding | it fails BY DESIGN when an upstream fails |
| three anchor counts: 420, 2955, zero | all three from a REIMPLEMENTED resolver → [[stop-reimplementing-the-instrument-run-the-real-checker]] |

⚠️ Two agents reached for a narrower view **one message apart**, each because it
had worked before. That is the tell: the narrowing is usually a habit that was
correct in its original context.

🔑 Related but distinct: a rule can be right in form and wrong in EVIDENCE. One
exclusion here was built on a docblock that was itself stale →
[[register-slugs-are-documented-as-frozen-and-integriq-renamed-its-own]].

## 🔑 A TALLY IN THE MOST OFFICIAL-LOOKING FILE IS A SNAPSHOT, NOT THE ANSWER

Fact-checking a public post, an agent "corrected" dossiq's capability count to
**80/85/41** by citing the tally row in the analysis markdown
(`M1-functionality.md`). The **shipping** data says **84/87/35**: six rows were
re-rated on 2026-09-08 after the work landed, logged in `_rerated` with a reason
each. The arithmetic closes exactly: 80+4, 85+2, 41−6.

⚠️ That reversion reintroduces the one error the features page says a reader
cannot check for themselves: **a rating claiming we lack something we shipped.**
Count the shipped artefact (`round2-data.json`, `src/data/capabilityComparison.json`),
never the analysis file that produced it.

🔑 **The agent's own generalisation, which is the durable part:**

> In both cases the wrong number came from the source that looked most settled.
> The only catch that went in our favour is also the only one where I went
> looking for the **mechanism** rather than for a **tally**.

**Looking for a tally finds a number someone already wrote. Looking for a
mechanism finds what is true now.** Same day, the same post's "nobody ships a
search provider" was false and was caught only by reading the provider
registration rather than a summary.
