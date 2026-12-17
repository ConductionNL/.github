---
name: screens-board-look-round6
description: "9-11 Oct 2026 programme bringing dossiq, pipelinq, portaliq (and shillinq) screens to the drawn boards via nextcloud-vue; ledger and resume block in ~/memcap-work/screens/round6/STATE.md"
metadata:
  node_type: memory
  type: project
  hub: hub_programmes
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-16T07:00:01.041Z
  visibility: public
---

Ruben's goal (9 Oct 2026): the apps on :8080 look like the boards at identity.conduction.nl/screens. Since 11 Oct also: pages are manifest configuration over abstract nextcloud-vue widgets ([[pages-are-manifest-config-over-abstract-widgets]]), contact person and organisation screens identical across pipelinq/dossiq/shillinq. Sample data need not match the boards (Ruben, 11 Oct).

**16 Oct 2026: a "weekly limit" 429 stopped Opus lanes in one session only; Ruben: we are on another account, the limit is not a constraint. A one-word probe agent tells you whether a model works.**

**State:** ledger `~/memcap-work/screens/round6/STATE.md`; its last section "RESUME BLOCK" says what to do after a restart. Briefs: PIXEL.md, ABSTRACT.md, LANE-COMMON.md; schema-version registry schema-versions.md; pixel tool tools/screens-diff.mjs; semaphore tools/heavy.sh; nextcloud-vue merge queue tools/ncvue-merge-queue.sh.

**How to apply:** on resume read the RESUME BLOCK first; merge rules in [[ui-rounds-merge-on-local-green-and-pixel-diff]]; crash lessons in [[starting-a-dozen-lanes-at-once-crashed-wsl]].

**Progress page (17 Oct 2026):** the round tracker is public at https://identity.conduction.nl/screens/progress (linked from /screens as "Build progress"), so Ruben can follow from any Claude account. Refresh both it and the per-board badges with `~/memcap-work/screens/round6/tools/publish-status.sh`, which merges into design-system main AND runs `wrangler deploy`; see [[identity-conduction-cloudflare-worker-deploy]].

## 21 Oct 2026: wound down
Ruben: "we are going through tokens a bit too quick, wind down the agents and store all progress, then focus on finishing dossiq." About 35 lanes stopped on the session limit, and the box rebooted. Every lane's agent id, clone and last step is in `~/memcap-work/screens/round6/RESUME-2026-10-21.md` and `RESUME-lanes-raw.txt`. **Lesson:** 30 parallel Opus lanes burned the session limit in about 3 hours, and 2 build slots meant most lanes sat waiting anyway. Keep lane count matched to the heavy queue (about 2 to 6), not to the agent cap. See [[use-more-subagents-to-go-faster]].

**2 Nov 2026 status (dossiq fix-everything round, Ruben's order):** r45 = 53 of 74 dossiq boards MATCH (r44: 40), strict failing items 163 -> 96. It came from one round: lanes DQ-CASE/LIST/ZT/DATA-R/TOOL/DEPS/REST, then batches b73, b74, nc-vue 24u5 and 24u6, and window 9d built against an nc-vue pack (window.sh NCV_APPS, pack-ncv-dev.sh). Summary: R20/DQ-M45/SUMMARY.md. Next: lanes R46-A..D on the 21 remaining boards, then b75 + 24u7, window 9e, r46. Resume from R20/DQ-M45/SUMMARY.md, R20/SCREENS-BACKLOG.md and R20/EXSET-LAND/PENDING-WINDOW-STEPS.md.

**4 Nov 2026 r46: 31 of 73 reads as a collapse from r45's 53 of 74, but the target moved.** A design round on 3 Nov (from d5e3f46, 18:31) redrew 64 dossiq boards with new capabilities and the measurement fast-forwards ds-main; all 23 flips and 385 of 387 failing items are on changed boards. Before reading a board-match number as a trend, pin the boards: run a control against the pre-round commit (94d3284), R20/DQ-M46B. Report both numbers.

**4 Nov 2026 WOUND DOWN (Ruben: tokens needed elsewhere).** PARKED 07:55 for standby: resume from R20/WINDDOWN-4NOV.md (state and plan at the top), then R20/SCREENS-BACKLOG.md and R20/LANES-ACTIVE.md. Next build queue when it restarts: a gap list per redrawn dossiq board (design round of 3 Nov), not yet written. Trap from DQ-PAD: `build.py --only` rewrites screens.json and drops other boards' caps and DqRondleiding's spec data; board PRs should keep main's screens.json plus their own height.

**5 Nov: PRs green alone, red together.** Merging 5 dossiq lane PRs one after another, each green on its own touched suites, left 7 vitest reds on development (settings, task pane, pills). After a burst of merges, run the full vitest suite once on development before the next burst.

**27 to 28 Oct 2026 (r32, r33, pl2) ledger map.** Work ran as lanes DQ-L1..L10 (dossiq boards), PQ-L1..L3 (pipelinq), DQ-DATA/DQ-DATA3, PQ-DATA/PQ-DATA2 (example sets), EXSET-LAND (:8080 windows), TOOL (compdiff), BOARD-SYNC (stats and i18n sweeps), and integrators INT-NCV (nc-vue batches 24t2g to 24t2l, each PR gated by 14 local gates) and INT-DQ (dossiq b50 to b54) and INT-PQ (pipelinq pq-b2..b5b). All under `~/memcap-work/screens/round6/R20/`: queues `INT-NCV/QUEUE.md` (`## 24t2x` sections), `INT-DQ-b27.md` (`# b5x candidates`), `INT-PQ.md` (`# pq-bN candidates`, `# Cuts`); data requests `DQ-DATA/INBOX.md`; tool bugs `TOOL/FLAGS.md`; claims `PQ-L1/TRIAGE-CLAIMS.md`; windows `EXSET-LAND/REFRESH-8x` markers; deletions `PURGE-27OCT/`. Numbers: dossiq r32 1 of 73 boards MATCH (flagged 105, failing 844), r33 3 of 74 (flagged 190 after the humaniq frame bug, failing 611, 664 on latest runs); pipelinq first run pl2: 102 of 110 boards measured, 0 match, 1709 failing. Stats PRs are design-system #627/#686/#706; deploying them to identity.conduction.nl needs Ruben's OK.
**Decision 11 (coordinator's list, applied from 27 Oct):** when board and example set disagree, the BOARD is amended to what the set/live holds (build.py rebuild, `board_fresh.py`, English catalogue updated, i18n check kept at 0) unless live is wrong; counts that are measurements are recounted from the seeded set after a REFRESH instead of seeded. This supersedes "sample data need not match the boards" (11 Oct) for the late-October rounds. Data gaps go to DQ-DATA/INBOX.md as one line each (board, element, what the board draws, what the set lacks). Shared parts shown on several boards must be drawn identically ("lesson 7").
