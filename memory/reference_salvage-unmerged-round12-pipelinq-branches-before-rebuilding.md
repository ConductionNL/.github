---
name: salvage-unmerged-round12-pipelinq-branches-before-rebuilding
description: "Pipelinq's round-12 board work (16-17 Oct 2026) sits on about ten remote branches that never got a PR; grep the remotes for the board name and salvage before building a Pq board."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

On 27 Oct 2026 PQ-L1 (pipelinq-to-zero, Pq boards A–H) built a website-enquiries page and an Advanced hub page from scratch, then found both already built on remote branches from screens round 12 (BLD-Pq-* lanes, LIVE-Pq queue, 16-17 Oct) that never got a PR and never reached development: `feature/round12-admin-shell` (admin page in tabs), `feature/round12-advanced-and-audit`, `feat/screens-afspraken`, `round12/pq-f-home`, `round12/pq-f-biexport`, `feat/screens-pq-b-*` (people, client-detail, contact-moments, enquiries, requests), `feat/website-submissions-lens`, `feat/round12-pq-kcc`, `feat/round12-pq-call`. Salvaged as `pq-zero/salvage-*` (merge development into them; l10n key by key, example set object by object; R20/PQ-L1/tools/l10n3.py, exset3.py).

Also: decision 179 (Ruben, 23 Oct 2026) retired the website-enquiry inbox. A form submits straight into a ticket; board PqAanvragen/PqAanvraagOmzetten becomes a lens over form tickets plus Link to a client (`feat/website-submissions-lens`), and the boards still draw the old inbox until amended.

**Why:** an open-PR search finds none of this; the branches have no PR. Two pages were rebuilt for nothing.
**How to apply:** before building a Pq (or any round-12) board, run `git log --remotes --not origin/development --format='%h %D %s' --grep=<BoardId>` and `git branch -r --contains <hit>`; judge it as in [[judging-whether-a-branch-is-really-unmerged]], then salvage in your own clone.

Related: [[check-for-a-parallel-fix-before-building-one]] · [[check-for-in-flight-work-in-every-repo-including-your-own]] · [[screens-board-look-round6]] · [[website-forms-to-pipelinq-leads-2026-07-11]]
