---
name: a-committed-generated-blob-goes-stale-on-the-branch
description: "A generated file committed to the repo is regenerated at BRANCH time, so any merge into the base between branching and merging makes it stale; local verification cannot see this, only the PR check that tests the merge preview."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5a10ff28-2812-4391-a2ff-66cc26a33b93
  modified: 2026-09-07T18:04:20.425Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

Shipping a **committed generated artifact** (an effective manifest, a canonical
fixture, a lockfile-shaped blob) buys correctness at runtime and costs one thing:
it is generated from the tree AT BRANCH TIME, and every merge into the base after
that makes it stale.

Measured on humaniq 2026-09-07, PR #370. `src/manifest.effective.json` was
generated on a branch cut before #366 landed. #366 added the setup wizard's
`demo-data` step and its `display: "cards"` key. The blob therefore shipped
missing a 38-line `setup` block, and `development` went RED on the very
`check:manifest-parity` check the same PR had added.

🔑 **Local verification cannot catch it.** `composer check:strict`, the gates and
the parity check ALL passed locally, because locally the base was also old. The
check that would have caught it is the PR's own, which tests the branch **merged
into** the base ([[a-pr-check-tests-the-merge-not-your-commit]]). I admin-merged with all 30 checks still
pending, so nothing ever evaluated the merge preview.

🔑 **Two rules, either one is enough:**

```bash
# before trusting a local run, put the branch on the current base
git fetch origin development && git rebase origin/development && <regenerate> && <verify>
# or simply let the one PR check that tests the merge finish
gh pr checks <n> | grep manifest-parity
```

⚠️ The local-verify-then-admin-merge path ([[local-verify-then-admin-merge]]) stays correct
for CI bottleneck, but it assumes the branch is ON the base. A branch that is
behind makes every local green a statement about the wrong tree.

## The secondary finding was worth having

`tests/fixtures/manifest-baseline/manifest-canonical.json` had ALSO been stale
since #366, and nothing noticed: parity checks 1 to 4 compare pages, menu and
routes, never `setup`. Only a whole-document comparison surfaced it. A fixture
compared field-by-field is unguarded everywhere the comparison does not look.

Related: [[a-page-template-drops-a-param-it-does-not-declare]], [[archiving-a-change-without-syncing-buries-its-requirements]], [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]].
