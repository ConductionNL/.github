---
name: two-prs-deleted-the-same-key-from-both-sides
description: "Two PRs that cannot see each other first duplicated a workflow input, then each removed a different copy — leaving zero, so the job silently skipped instead of failing loudly."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-16T13:06:42.115Z
  hub: evergreen-refs
  visibility: public
---

shillinq, 2026-08-16, same key, same day, both directions.

`enable-playwright` / `playwright-test-path` in `code-quality.yml`:

1. **#564 and #440 each ADDED the pair** to the same `with:` block, independently.
   Duplicate YAML keys ⇒ GitHub rejects the file ⇒ a run titled by its **path**
   with **ZERO jobs**. → [never-started](reference_a-workflow-that-never-started-is-not-a-failing-job.md)
2. My #856 fixed it by removing the copy further up, leaving one.
3. **#853 had branched BEFORE that fix**, hit the same duplicate, and resolved it
   by removing **the other** copy. Net: **zero declarations**.
4. `enable-playwright` fell back to its `false` default and
   `E2E Tests (Playwright)` reported **skipped**.

🔴🔥🔥🔥 **CASE 2 IS THE WORSE FAILURE.** A workflow that will not parse is at
least loudly red. A **SKIPPED job renders identically to a passing one** in the
Quality Report — so 53 specs stopped running with nothing anywhere saying so.

🔑 **A SUBSET-VS-BASELINE MERGE RULE CANNOT SEE THIS.** Mine compares
`conclusion=="failure"`. On the baseline the job was `skipped`, so a PR where it
genuinely FAILED looked like a new failure — and in the other direction, a
baseline that skips a job can never "cover" a PR's red for it. **Treat `skipped`
on the baseline as NO VERDICT, not as clean.**

🔑 **The pattern to watch: two PRs editing the same config block.** Neither is
wrong on its own; the merge ORDER creates the defect, and the second fixer
cannot see the first fix. After merging any two branches that touch one config
mapping:
- scan for duplicate keys (`yaml.safe_load` silently keeps the last value — use
  a loader that reports duplicates, and plant `a: 1 / a: 3` to prove it works);
- then assert the key is **present exactly once**, not merely non-duplicated.
  "No duplicates" and "declared" are different checks, and this bug passed the
  first while failing the second.

Related: [[a-workflow-that-never-started-is-not-a-failing-job]] ·
[[cancelled-is-not-failed-and-red-bases]]
