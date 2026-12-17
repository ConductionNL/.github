---
name: a-deleted-widget-can-take-a-side-effect-with-it
description: "Removing a card for its visuals silently removed the data back-fill it ran on mount (dossiq InitiatorSection wrote the requester projection); check what a component WRITES before deleting it, and what a merged PR's squash actually carried"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed8de7fd-8775-4fc4-a96a-4bed77928131
  modified: 2026-09-13T07:34:30.975Z
  hub: hub_blast-radius
  visibility: public
---

Learned 2026-09-13 on dossiq's case page.

**A component removed for how it looks can carry a write nobody sees.**
Ruben asked for the initiator card to go. `InitiatorSection.vue` also ran
`fillProjectionFromRequester()` on mount: a case saved with only the
`requester` uuid (the semantic handoff writes it that way) got its
`initiatorType`, `initiatorSourceId` and `initiatorDisplayName` written back,
and the case list's Requester column and filter read those. Deleting the
card deleted the back-fill; nothing errored, the e2e test that would have
caught it still pointed at the card's testid and had never been run. The
fix was a headless `RequesterProjection` mounted through the page's
`actionsComponent` slot (the one place a manifest detail page mounts a
component on load without a grid cell).

🔑 Before deleting a component: `grep -n "saveObject\|patch\|\.update(\|axios\.(post|put)"`
in it. A mounted side effect is a feature with no surface.

**A merged PR is not a merged branch.** dossiq #2601 was squash-merged by
Ruben at 16:08 with ONE commit on it; I pushed seven more to the same branch
afterwards, and the PR page still read MERGED. `git log origin/development..
origin/<branch>` lists every commit either way (squash rewrites them), so
compare the merge commit's `--stat` against the branch to see what landed.

**Stacked PRs and `git checkout --theirs`.** `--theirs` on a conflicted file
takes the WHOLE file, not the hunks: every non-conflicting change of yours in
that file is gone. Diff against your saved copy afterwards.

Related: [[reusing-the-files-app-outside-the-files-page]], [[hub_blast-radius]].
