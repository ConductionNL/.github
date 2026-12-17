---
name: a-fix-merged-to-main-is-reverted-by-the-next-promotion
description: "The fleet back-merge is a `-s ours` merge that changes 0 files, so it moves the merge base without carrying content. A fix merged directly to main is therefore silently reverted by the next development->beta->main promotion."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-30T18:53:23.404Z
  hub: hub_ci-stale-world
  visibility: public
---

🔴🔥 **Merging a fix straight to `main` does not keep it there.** The next
`development -> beta -> main` promotion overwrites it, because `development` never received
it and the merge resolves in the incoming branch's favour.

**Measured 2026-08-30, end to end.** I merged two grouped Dependabot PRs directly into
`main` (openregister#3118, opencatalogi#1242 — the route `.github#642` sanctioned). Alerts
fell immediately: openregister 62 -> 36, opencatalogi 134 -> 38. Hours later the promotions
merged and both went straight back to **62** and **134**.

Not a squash — I checked, every promotion commit had 2 parents. The content simply lost:

```
openregister docs/package.json  @docusaurus/core
  at my merge commit 47dc758c : ^3.10.2
  on main now                 : ^3.7.0
```

## Why the back-merge does not save you

`.github#642` pairs the `dependabot/* -> main` allowance with `fleet-back-merge.yml` to
"carry what lands back downstream". It runs, it merges, and it carries **nothing**:

```
openregister#3135  sync/main-to-beta        -> beta         parents=2  files_changed=0
openregister#3136  sync/beta-to-development -> development  parents=2  files_changed=0
```

Those are `-s ours` merges. That shape is deliberate and correct for its actual job —
moving a stale merge base so a promotion stops conflicting, where
**[[converging-development-beta-and-main]] notes a 0-file merge IS the payload** — but it is
structurally incapable of propagating content downward. So the two halves of #642 do not
compose: the allowance puts fixes on `main`, and the back-merge cannot bring them down
before the next promotion runs them over.

🔑 **Land dependency and code fixes on `development`.** It is the only branch the promotion
flow carries *upward*. This is also why the 06:57 fleet sweep setting
`target-branch: development` was the right call, and why reverting it would have made this
worse rather than better.

🔑 **If a fix must go to `main` (a genuine hotfix), open the matching PR against
`development` in the same breath.** Do not rely on the back-merge to do it.

⚠️ **Verify by content, not by "MERGED".** Both PRs showed `state=MERGED` with a real merge
commit the whole time. The tell was the alert count returning to its exact pre-fix value —
`62` and `134` — which is what sent me to compare the blob at the merge commit against the
blob on `main` → [[a-refactor-dropped-a-merged-behaviour-change]].

## The promotions were still strongly net positive

Same run, apps whose fixes were already on `development`: **launchpad 116 -> 25** and
**zaakafhandelapp 152 -> 31**. thematiq's held at 30. Promotion does drain the backlog; it
just cannot preserve what only ever existed on `main`.
