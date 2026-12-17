---
name: dossiq-r20-lane-programme-ledgers-and-window-mechanics
description: "How the 23 to 24 Oct 2026 dossiq board-match programme (lanes DQ-L1..L10, DQ-ADMIN, DQ-DATA, REINT, FIN, RULES, CONTACT, TOOL) was ledgered, batched and deployed; where the ledgers live and the rules every lane followed."
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

State as of 24 Oct 2026 (later state is in screens-board-look-round6). Lanes prepare, the coordinator merges; lanes never merge, never write to :8080 (read-only for them), and may not open a PR where the classifier denies `gh pr create`.
- **Ledgers (under ~/memcap-work/screens/round6):** `INT-NCV/QUEUE.md` (nc-vue candidates per batch: 24t1c, d, e, f, g, h ... n; each integration PR stacked on the previous, merge #1877 then #1878 ...), `R20/INT-DQ-b27.md` (dossiq candidates per batch b33 to b37, plus the version register: caseType, case, propertyDefinition and schema numbers claimed per lane, next free number), `R20/<LANE>/CLAIMED.md` (claims and resume point), `R20/<LANE>/TRIAGE.md`, `R20/DQ-DATA/INBOX.md` (data gaps for example data), `R20/TOOL/FLAGS.md` (compdiff tool flags with reproductions), `R20/WIND-DOWN.md`, `R20/DECISIONS-FOR-RUBEN.md`.
- **Merge rules:** every branch is spec-first (openspec change, test red on development then green); pairs that must land together are written in the ledger line ("HOLD until nc-vue release", an older library prints a literal token or shows a wrong value); manifest schema bumps collide (2.149 to 2.155 renumbered at fold time and the hash re-recorded); each nc-vue batch releases via development, beta, main with `gh pr merge --merge --admin` after all checks; dossiq then bumps `^2.1xx` and re-vendors the schema (the vendored copy can lead the published schema).
- **:8080 window:** `R20/EXSET-LAND/window.sh` phases pull, dups, data, fleet, health; a `REFRESH-<n>` marker means "measure now" and `WINDOW-DONE` means the window closed; lanes measure only after the marker (rounds, see fix-deploy-then-measure-rounds).
- **Tool rule:** compdiff tolerance stays 2px: two runs of the same boards on one build drifted 0.0px over 194 values (design-system #400), so 3 to 4px flags are real board/code differences, not noise. Where boards disagree, the majority wins (card inset 22px, title gap 14px, confirm width 560, dialog top 88 kept by Ruben); where a board fails WCAG AA the board is amended (white text on #6f95c4 is 3.1:1).
**Why:** the lanes could not be resumed from chat alone; the ledgers carried everything.
**How to apply:** on resume read WIND-DOWN.md, then the queue ledgers, then the lane CLAIMED.md files; never merge a "HOLD" line before its partner.

Related: [[screens-board-look-round6]] [[fix-deploy-then-measure-rounds]]
