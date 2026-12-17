---
name: a-checkpoint-commit-of-an-interrupted-merge-commits-the-conflict-markers
description: 2026-09-01 — after a host restart I checkpoint-committed agent clones with `git add -A`; four were mid-`git merge` and the commits carried `<<<<<<<` markers into pushed PR heads
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

# A checkpoint commit of an interrupted merge commits the conflict markers

**What happened (2026-09-01, flow batch):** the host restarted while four agents were
mid `git merge origin/development`. My recovery routine committed every dirty clone
("wip: checkpoint") and pushed. Four commits carried conflict markers in
`Application.php`, `TaskService.php`, `TaskMapper.php`, `info.xml` etc., and one
landed on an open PR head (#3272), turning its CI red with parse errors.

**Why the routine did not notice:** MERGE_HEAD was already gone (the restart killed git
mid-way or the agent had run `git add` on some files), so `git status` showed plain
modified files; `git add -A` + `commit` does not check for markers.

**How to apply:** before checkpoint-committing someone else's tree, run
`git grep -l -E '^(<<<<<<<|>>>>>>>) ' -- .` and check for `.git/MERGE_HEAD`; if either
hits, commit NOTHING and leave the tree for the owner (or resolve it yourself). Also
exclude `node_modules` (a symlink got committed twice). Related:
[[a-full-tree-phpmd-run-oom-kills-the-host-and-the-session]].

## Second incident (2026-10-11, nextcloud-vue #1476)
A scripted conflict resolution (python with asserts) failed on an assertion, but the next
steps were chained with `;`, so `git add && git commit && git push` ran anyway and pushed
`<<<<<<<` markers in `e2e/harness/App.vue`. Caught only because eslint printed exit 1 in the
same output. **How to apply:** chain resolve → marker scan → commit with `&&` (or
`set -e`), and gate every merge commit on
`git grep -cE '^(<<<<<<< |>>>>>>> )' -- . | wc -l` == 0 before `git commit`.
