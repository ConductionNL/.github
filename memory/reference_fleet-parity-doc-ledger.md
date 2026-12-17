---
name: fleet-parity-doc-ledger
description: Updates owed to the Fleet parity plan Claude Docs doc that the switched account could not apply on 2026-09-26; apply when the doc is reachable.
metadata:
  type: reference
  node_type: memory
  hub: hub_history
  visibility: public
---

# Updates owed to the "Fleet parity plan" doc (project aaa72ce2-1635-4fc6-bf04-42fd1721e3b7, node 36f62066-bfb5)

Since the 13:00 session switch this account cannot read or write the doc (access denied on read and write). Do NOT republish a copy: an account switch can reverse. Apply these when the doc is reachable again (last applied rev: 25).

Status table:
- integriq, defects filed: "13 issues + 2 comments, done; lane survived a session-limit kill" (was "lane running")
- portaliq, strict findings: 0; defects filed: "18 issues + 1 on dossiq, done; 1 of 18 refuted"
- buildiq, keepiq, planninq: split the grouped row into three rows once each lands (PR numbers, rated rows, strict 0, issues)

Narrative:
- "Where it stands": 20 of 21 products indexed (market-intelligence#168, 26 Sep, versioniq has no development branch), 616 sibling-owed rows, strict totals 1,916 all in dossiq (846), pipelinq (1,012) and learniq (58); nine matrices in the morning wave and two in the afternoon, eleven correction PRs, hydra#703 and #704 carry 24 new skill rules.
- "After the matrices": the four hydra parity skills carry the wave-1 lessons (hydra#703).
- "Rules that cost real time": add "an account session limit killed 13 agents at 10:25; every lane resumed from disk because seeds were pushed and packs written incrementally" and "a reader that spawns helpers loses them on a forced hand-back".
- "Decisions for Ruben": Sonnet readers were throttled twice today at nine concurrent across three lanes; the afternoon ran every reader on Opus. Default proposal: Opus for readers, Sonnet only for single-lane runs.
- planninq: "yes, #645 (26 Sep); deck, openproject, plane, kanboard driven from round-4"; 148 + 9 pending; strict 0; issues lane running; research: 0 under its own slug (sits under procest)
- cross-lane corrections applied: 11 PRs (decidiq#1388, opencatalogi#1614, dossiq#3133, shillinq#1694, stackiq#1088, filinq#1189, humaniq#493, larpinq#737, hermiq#954, integriq#2178, portaliq#713), verifier identical before and after
- buildiq: "yes, #913 (26 Sep)"; 207 + 1 pending; strict 0; issues lane running; research: 0 under its own slug (app-builder folder, openregister/launchpad/procest slugs)
- planninq issues: "12 issues + 2 comments, done"
- keepiq: "yes, #737 (26 Sep)"; 191; strict 0; issues lane running; research: 0 (true cold start)
- buildiq issues: "16 issues + 2 on openregister + 1 on nextcloud-vue + 1 comment, done"
- round-2 corrections and owner normalisation: 8 PRs (planninq#659, buildiq#931, filinq#1191, hermiq#956, humaniq#495, pipelinq#2028, portaliq#716, shillinq#1696), verifier identical; every built.owner is now an org/repo slug
- keepiq issues: "18 issues + 4 comments, done"
- learniq evidence backfill: #937 (34 cells) and #939 (24 cells), cell-without-evidence 0; four contested cells go to the round-3 corrections
- round-3 corrections: keepiq#757, learniq#941; dossiq evidence backfill dossiq#3135 (846 → 0 strict); hydra#705 third skills fold
- pipelinq evidence backfill: pipelinq#2030 (1,007 → 0 cell-without-evidence; 5 stale readings remain by design; 20 re-rates)
- final corrections: dossiq#3137, keepiq#759, pipelinq#2032; no placeholder evidence left anywhere
- closing: thematiq#667 (82 placeholder cells → 78 unknown), owners shillinq#1698, larpinq#739, portaliq#718; index market-intelligence#170: 20/21, strict 0, 40 stale readings, 615 sibling-owed rows, 23 owner values all canonical


**Applied 2026-09-26 ~16:20 at rev 27** after the account switch back. Grammar lessons: `as: text` on a paragraph that held a `<code>` run re-applies that mark to the whole new text and leaves a stray tail character; use `as: markdown` (re-creates the block, code spans as backticks) and a `find` replace for any leftover tail. Empty cells hold an empty paragraph (h e3b0c442) that takes `as: text` with `ifHash`. Table rows insert with `as: blocks` type row/cell/paragraph/text; `side: end` on the table id or `after` a row id.

**Applied 2026-09-27 ~04:30 at rev 29:** every wave-5 outcome per product, the index totals, a new section on what needs a decision (pipelinq portal dark since 5 Sep, decidiq notices dropped, the cross-product tender gaps) and a decisions row for the two classifier-denied actions. Owed after rev 29: corrections round 5 result, buildiq and versioniq issues lanes.

**Applied 2026-09-27 at rev 31:** the fix-wave section. Owed after rev 31: learniq#983 live-check result, defects column per product.

## 27 Sep ~12:40: doc unreachable again (role forbidden)
After the WSL restart the session runs as a worker account and the Fleet parity plan read returns forbidden/role. Not republished, per the standing rule. Owed at rev 33: learniq#983 closed (7 PRs, or#4074 + or#4075 open), planninq timetabling scan (#665, four columns, 89 rows, 75 owed by learniq), index rerun and issues once their lanes hand back.

## Applied at rev 33 (27 Sep, after the account switched back)
- Where-it-stands paragraph on mi#188 numbers + own-rating and build-state totals; planninq/learniq/openregister rows in the status table; #983 paragraph rewritten as closed; mistakes paragraph now four (the #984 regression); new sections "The timetabling scan, 27 September" and "What is not specified" before Decisions; three decision rows (or#4074/#4075/#4078, where the timetabling columns live, gap rows → OpenSpec).
- Grammar: insert uses `source:{from,as}` and `side: before|end`; replace uses `with:{from,as}`; blocks insert on a table id with side end appends rows.
- Nothing owed at rev 33.

## Applied at rev 34 (28 Sep ~10:30, account back on rubenvdlinde)
- Where-it-stands on mi#192 numbers + build-state totals; "What is not specified" paragraph marked as pre-pass record; new section "The OpenSpec pass, 27 to 28 September" (method, numbers, defects, kills, two wrong readings, two overturnable rows); four decision rows (build the specified changes, approval stand-in, planninq#685, policy line + C: disk). Nothing owed at rev 34 except the status-table per-product rows, which still show wave-5 defect counts (fine as history).

**Rev 35 applied 28 Sep 23:45** (node 36f62066-bfb5, project aaa72ce2-…, reachable under a worker account too): new section "Fix wave 2 and the live pass, 28 September" after the OpenSpec-pass section; 4 decision rows appended (breaking-change refuse vs record; four lane value choices; delta-header gate + S3 D3; dev instance faults). Where-it-stands paragraph NOT touched (numbers unchanged).
