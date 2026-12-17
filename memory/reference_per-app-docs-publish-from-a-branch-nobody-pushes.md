---
name: per-app-docs-publish-from-a-branch-nobody-pushes
description: "Each app's documentation.yml deploys only on a push to a `documentation` branch that is thousands of commits stale, so docs merged to development never reach readers"
metadata:
  node_type: memory
  type: reference
  originSessionId: c0c5d485-dfc3-4b5e-9df1-7fe144d23bab
  modified: 2026-08-29T09:13:59.643Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Measured 2026-08-29 while checking whether the demo setup pages had reached
readers. Each app's `.github/workflows/documentation.yml` is:

```yaml
on:
  push:
    branches: [documentation]
  pull_request:
    branches: [documentation]
```

**Not `development`, not `main` — a dedicated `documentation` branch.** Nobody
pushes to it. openregister's last docs run was **2026-05-25**, three months
before this measurement, and `development` is **2,958 commits ahead** of its
`documentation` branch. Same shape elsewhere: opencatalogi 983 ahead, hermiq
572 ahead.

The deploy target is also wrong or gone: openregister declares
`cname: openregisters.app`, which answers **404**. Meanwhile
`openregister.conduction.nl` answers 200 — so a docs site exists, served by
something other than this workflow.

**Why:** merging a docs change to `development` satisfies every gate and every
review, and publishes nothing. The pipeline's trigger and the branch everyone
works on are different branches, and nothing reports the gap.

**How to apply:** before claiming an app's documentation change is delivered,
check that the docs site actually serves it — not that the PR merged. Fixing
this properly is a fleet programme (21 repos, thousands of commits behind, plus
a cname that 404s), not a per-PR task. Related:
[[a-shipped-step-dated-before-its-users-reaches-nobody]] — the same lesson one
level up.
