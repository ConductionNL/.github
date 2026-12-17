---
name: a-green-run-list-can-be-all-non-quality-workflows
description: gh run list showed three completed/success runs on development and none of them was the quality pipeline — check the workflow NAME, not just the conclusion
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

After a merge to `development`, `gh run list --branch development` returned:

```
32308047888 completed success
32308047477 completed success
32308047474 completed success
```

Three greens. I nearly read that as "the merge is verified".

They were **Branch Protection**, **Branch Policy** and **Merge Hygiene** —
**one job each**. The `Code Quality` workflow, the one carrying eslint,
stylelint, unit tests, PHPUnit and the Playwright E2E job, was `queued` and
had not run at all.

🔑 **Query the workflow NAME, never the bare conclusion:**

```
gh run list --branch development --json databaseId,name,status,conclusion \
  --jq '.[] | "\(.databaseId) \(.name) :: \(.status)/\(.conclusion)"'
```

and confirm `jobs|length` is plausible — a 1-job "success" is never the
quality pipeline.

⚠️ Also: while an org-wide Actions queue is backed up, `gh pr checks` reports
runs cancelled by the **concurrency group** as `fail`. 26 "fail" rows at 0s
with `status=queued` on the parent run is a SUPERSEDED run, not a red build.
Correlate with `.status` and `.conclusion == "cancelled"` before believing it.

This is the same family as [[gh-cli-reports-absence-as-success]] — the
instrument answered a question I did not ask.
