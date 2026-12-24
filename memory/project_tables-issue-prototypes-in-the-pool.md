---
name: tables-issue-prototypes-in-the-pool
description: "17 Dec 2026: every nextcloud/tables project issue #3420-#3481 is being prototyped in cloud pool lanes tables-proto-base + tables-proto-w1..w11 as DRAFT PRs on ConductionNL/tables (base proto/base), each with an insight note in tables-proto/insights/<n>.md on sig-pipeline/state"
metadata:
  type: project
  hub: hub_programmes
  visibility: public
---

Ruben, 17 Dec 2026: build ALL code for ALL 62 project issues before the maintainers review them, to find what the issue texts get wrong. Decisions: cloud pool (not local), build everything as prototypes even where a colleague owns the item, draft fork PR + insight note per issue, all waves at once.

- State branch `sig-pipeline/state`: `tables-proto/` (issues/ export of text + comments as of 17 Dec, plan/ public plan docs, BASE.md, insights/). Prompts `app-lanes/prompts/tables-proto-base.md` and `tables-proto.md`.
- `tables-proto-base` (prio 20) builds fork branch `proto/base` = upstream main + open upstream PRs (#3138 stack, #3213-#3217, #3482, #3509, fixes) + fork data-layer leaves; w-lanes wait for `STATUS: ready` in BASE.md.
- Lanes keep `Assisted-by` (nextcloud/* exception, overrides WORKER.md no-trailer rule); never touch nextcloud/* on GitHub; PRs always draft, never base main/main-forked.
- Coordinator job here: read insights/, turn them into proposed issue edits for Ruben to approve before each batch goes to blizzz/enjeck ([[nextcloud-tables-maintainer-preferences]]).

Related: [[one-coordinator-account-and-a-worker-pool]], a private note.
