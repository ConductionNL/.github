---
name: a-promotion-diffed-against-its-target-measures-the-wrong-thing
description: "Diff-scoped gates and the coverage ratchet take the PR target as base, which makes a beta-to-main promotion look like thousands of commits of new code"
metadata:
  node_type: memory
  type: reference
  originSessionId: c0c5d485-dfc3-4b5e-9df1-7fe144d23bab
  modified: 2026-08-28T18:36:35.883Z
  hub: hub_ci-stale-world
  visibility: public
---

Measured 2026-08-28 on openregister#2975 (`hotfix/… → main`, **5,782 commits**).
Two independent gate systems both judged a promotion against the wrong base:

- **Hydra gates** diff against the PR's TARGET branch. gate-16 reported 256
  changed methods missing `@spec`, plus gate-83 and gate-70 — on a tree
  byte-identical to `beta`, where the SAME content passed Hydra Gates green on
  #2972. Fixed in ConductionNL/.github#629: a promotion now diffs against the
  branch it promotes FROM (`main` ← `beta`, `beta` ← `development`).
- **The coverage ratchet** already exempted a promotion, but scoped the
  exemption to a `development`/`beta` HEAD ref. A promotion needing conflict
  resolution is carried on a `hotfix/*` branch, which matched nothing — so it
  tried to boot the previous release point and fatalled
  (`OCP\DB\IResult@anonymous contains 6 abstract methods` under NC stable34).
  Fixed in #627.

**Why:** "what does this PR add?" is answered by the target branch for ordinary
work and by the SOURCE branch for a promotion, where every commit already faced
the gates on its way in.

**How to apply:** a diff-scoped gate failing en masse on a promotion is a base
problem, not a quality problem — check whether the identical content passed on
the source branch before fixing anything. Note the fix is a re-based diff, not a
skip: a hotfix carrying genuinely new code still shows it against `beta`.
Related: [[a-rename-detonates-every-diff-scoped-gate]],
[[a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction]],
[[the-gate-runner-judges-nothing-without-a-delta-base]].
