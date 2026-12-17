---
name: temporal-correlation-is-not-causation-name-the-code-path
description: "I blamed the wrong merge three times in one day from 'X merged, then Y broke minutes later'; the refutation each time was cheap and structural, not temporal"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-probe-design
  visibility: public
---

On 2026-09-12 I attributed three breakages from timing alone and was wrong every time.

1. **"My dependabot merges desynced two lock files."** They did not. `main` was clean on all 21 apps; the **sync merge** creates the desync by carrying `package.json` across while keeping `development`'s `package-lock.json`.
2. **"Six new suppressions arrived via the beta sync."** They did not. The sync commit had **one parent and changed zero files**; the commits I traced were **ancestors of the baseline**, so already counted. `git log -S` finds where text FIRST appeared in history, not what a range ADDED.
3. **"openregister#3638 broke fleet demo-seeding."** It did not. **#3661** did.

🔑 **Timing cannot separate candidates inside the same window, and the window is always fuller than it looks.** #3661 merged 11:47:53Z, #3638 at 12:07:39Z, the breakage between 09:35 and 12:10. **Nine** openregister commits sat in that window. I had picked the one whose TITLE sounded related ("a version check skips the schema" against an `HTTP 412 Precondition Failed`) — a semantic coincidence, not evidence.

**What refuted it, all cheap and structural:**
- **Line ranges.** #3638's hunks are confined to `importRegister` (lines 844-1037); the failure is in `importSchema` (2072/2473/2496).
- **Did the code even run?** #3638's new log line appears **0 times** in the failing log.
- **Did the error string exist before?** `git grep ALLOWED_ANNOTATION_KEYS <sha>^` → 0 hits, so #3661 introduced it.
- **One changed value, everything else identical.** `ticket_schema` was `55` in the last green run and `""` in the first red one, with every later schema id shifted down by exactly one: one schema stopped being created.
- **Counterfactual on the real payloads.** `origin/development` refuses 19 of 20 shipped annotation blocks; the fix refuses 0.

⚠️ **A negative result may not exonerate what you think.** dossiq was clean, which seemed to clear OpenRegister. It did not: dossiq's `ci-seed.sh` makes **no** `reimport` or `seed-demo-data` call at all, so it never exercised the path. **Check that the clean case actually runs the code before treating it as a control.**

**How to file it instead:** state the hypothesis AS a hypothesis to the agent doing the work, name the evidence that would refute it, and ask to be corrected. All three were caught because they were sent out that way. Related: [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]] · [[hub_ci-lies]]

🔑 Unrelated but found the same day: **`~/.pdepend` was 14 GB and silently poisoning local phpmd** — it reported `validate() has 124 lines` for an 83-line method from a stale parse cache. Clear it when phpmd reports a metric that disagrees with the file.
