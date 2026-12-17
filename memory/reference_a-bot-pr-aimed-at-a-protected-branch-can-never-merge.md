---
name: a-bot-pr-aimed-at-a-protected-branch-can-never-merge
description: "dependabot with no target-branch opens against the DEFAULT branch; where that is main, branch protection refuses it forever and the PRs accumulate"
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-26T21:34:44.984Z
  hub: hub_release-and-branch-protection
  visibility: public
---

`dependabot.yml` with no `target-branch` opens against the repository's
**default** branch. Where that default is `main`, the fleet's
`branch-protection / check-branch` refuses any PR to `main` that does not come
from `beta` or `hotfix/*` — so **every one of those PRs is unmergeable by
construction**, and they pile up one per dependency per week, forever.

Measured 2026-08-26: 78 open dependabot PRs across the fleet. On the repos
whose default is `main` they all sat against `main`, every one failing
`branch-protection / check-branch`.

🔑 **THE SPLIT IS THE DEFAULT BRANCH, NOT THE CONFIG.** I first reported "15
repos need this fix" from the absence of `target-branch` alone. Wrong: six of
them (larpinq, pipelinq, learniq, portaliq, keepiq, hermiq) already **default to
`development`**, so dependabot was targeting the right branch implicitly and
nothing was broken. Only the eight defaulting to `main` were actually
accumulating. Check `.default_branch`, not just the config.

Setting it explicitly is still worth it on the others — it stops the behaviour
depending on the default never changing — but say so honestly rather than
calling it a fix.

⚠️ **INSERTING THE KEY AFTER `interval:` PRODUCES INVALID YAML.** Some schedule
blocks carry more than one key:

    schedule:
      interval: "weekly"
      day: saturday

Inserting `target-branch` at the schedule's own indent after `interval:`
orphans `day:` into a broken mapping. Anchor on `directory:` instead — a
required sibling at the right indent — and **parse every result** before
writing it. That check caught this, and caught one repo whose result did not
validate at all (versioniq), which I then left alone.

**This is the same family as [[the-release-loop-opens-prs-nobody-merges]],
from a different cause:** there the bump PR carried `[skip ci]` so the one
required check never ran and auto-merge could never fire; here the PR is aimed
at a branch that refuses it. Both look like "a bot is noisy" and are really
"a bot is producing work that CANNOT complete".

🔑 **THE TELL FOR BOTH: a bot backlog that only grows.** If nothing in it has
merged in weeks, the question is not "should we merge these" but "what makes
merging impossible".
