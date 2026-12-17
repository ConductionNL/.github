---
name: openregister-main-merges-wait-for-the-integrator-session
description: "On 12 Nov 2026 the openregister integrator session asked other sessions to stop merging into openregister main because every move of main forces its full rebuild; queue PR numbers with it instead"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

I had merged openregister PRs since 10:15 UTC before the request reached me; a hold until 18:00 UTC followed (decision 397). After that, openregister PRs were opened but not merged: their numbers went into `~/memcap-work/build-all/coverage/OR-QUEUE.txt` and to the integrator, which landed them as a "docs batch" (#9997, #10016-#10018, #10036, #10047-#10049, #10111).

**How to apply:** before merging into openregister main, check whether an integrator session owns main; if so, queue PR numbers with it. Resolve its current name via `~/.claude/sessions/<pid>.json` or a notes file.

Related: [[reach-a-peer-session-through-a-notes-file-when-its-name-changes]], [[develop-on-main-with-stable-version-branches]]
