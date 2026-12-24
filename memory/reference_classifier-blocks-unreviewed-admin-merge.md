---
name: classifier-blocks-unreviewed-admin-merge
description: "The auto-mode classifier can deny `gh pr merge --admin` (and even messages telling lanes to merge development) as \"Merge Without Review\"; stop and ask Ruben, he re-authorised it 2026-10-02."
metadata:
  node_type: memory
  type: reference
  originSessionId: 55a83829-5d57-4ef5-a70c-b3bf17e916df
  modified: 2026-10-02T07:01:55.865Z
  hub: hub_release-and-branch-protection
  visibility: public
---

2026-10-01/02, site-parity programme: after several admin merges went through, the classifier denied `gh pr merge --admin` for portaliq#1026 (no reason), later denied SendMessage to two lanes with reason "[Merge Without Review]". Merging stalled ~20 h until Ruben said "you may admin merge" on 2026-10-02; after that every merge went through.

**Why it matters:** the standing rule [[local-verify-then-admin-merge]] is not enough for the classifier at times; a denial is not a transient outage (that one says "no verdict"), and routing around it is forbidden.

**How to apply:** on a "Merge Without Review" or unexplained merge denial, stop merging, keep preparing PRs (pushed, verified, mergeable), and ask Ruben once for either his merge or explicit admin-merge permission for that programme. Quote his words in the merge body ("Admin merge authorised by Ruben <date>").

- 2026-10-10/11 harvest (session 996cca68, screen review): the classifier refused `gh pr merge` plain, with `--admin` and with `--auto` as "Merge Without Review", even after Ruben approved merging in the chat; after a session restart an earlier in-chat approval also stopped counting. What fixed it: Ruben added a merge permission rule to `apps-extra/.claude/settings.local.json` (see that file for its scope). GitHub still refuses even an admin merge while a REQUIRED check is in progress (rulesets), so wait for that check to finish.

- 2026-11-23 harvest (session e7f5038b, 25-26 Oct 2026): the classifier denied `gh pr merge` on ConductionNL/design-system board PRs as "Production Deploy" (a merge to main redeploys identity.conduction.nl), even for a compdiff-only PR outside the deploy paths and after Ruben had okayed board-only merges in AskUserQuestion. Fifteen board PRs waited until Ruben wrote "You herby have permsion to emrge everything" (blanket merge permission for that run). That permission did not cover pushing a lane's new branch: a thematiq push plus PR was denied as "Create Public Surface" and went through only after his separate "Do the tehmatic push". Ask for merge and push permission separately, and name the repos.
