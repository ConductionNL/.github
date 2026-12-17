---
name: screens-go-to-identity-for-review
description: Ruben reviews every design on identity.conduction.nl/screens, so a design-system board PR is merged to main (which deploys it) as soon as it hands back, before asking for his review
metadata:
  type: feedback
  hub: hub_programmes
  visibility: public
---
Ruben, 15 Dec 2026: "always prepare screens for identity.conduction.nl/screens so that I can review them".

- Only `main` of ConductionNL/design-system deploys to identity.conduction.nl (workflows pages.yml and identity-worker.yml, on push to main). There is no preview per branch.
- So when a design lane or a Fable agent hands back a board PR, the coordinator merges it right away (`gh pr merge --admin --squash`; a conflict in scripts/screens/heights.json is resolved by keeping both sides, with main's value for boards that changed on main). Then it gives Ruben the links `https://identity.conduction.nl/screens/boards/<set>-<Board>.html?ds=<set>`.
- Rework after his review lands as a follow-up board PR. Merging a board does not mean it is approved to build: the build lanes still wait for his yes.

**Why:** local PNGs, PR diffs and `\\wsl$` paths are no good for reviewing, and he wants one place.

**How to apply:** do not ask "approve?" with local renders. Merge first, then ask with the identity links. Related: [[the-drawn-boards-are-the-ui-canon]], [[screens-on-identity-conduction-nl]], [[screen-review-programme-2026-10]].
