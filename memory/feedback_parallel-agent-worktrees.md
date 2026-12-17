---
name: parallel-agent-worktrees
description: When launching parallel subagents that modify the same repo, each must use a git worktree to avoid branch conflicts
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

Always use git worktrees when launching parallel subagents that work on different specs in the same repository. Without worktrees, agents compete for branch state causing lost work and merge conflicts.

**Why:** During spec implementation, 2 parallel agents on larpingapp caused branch switching conflicts — one agent's checkout overwrote the other's working state.

**How to apply:** When spawning N parallel agents for the same repo, include worktree setup in each agent's prompt:
```bash
git worktree add /tmp/worktrees/{repo}-{spec-name} -b feature/{spec-name} {base-branch}
cd /tmp/worktrees/{repo}-{spec-name}
# ... work ...
git push -u origin feature/{spec-name}
git worktree remove /tmp/worktrees/{repo}-{spec-name}
```

For agents on DIFFERENT repos, worktrees are not needed — each submodule is already isolated.

## 🔥🔥 2026-08-10 — three ways parallel agents collided, all in one session

**1. A SHARED SCRATCHPAD PATH IS A CONTENDED PATH.** Two sessions both wrote
`<scratchpad>/pr-body.md`. One agent's patch script threw, but the following
`cp` was **newline-separated rather than `&&`-chained**, so it ran anyway — and
uploaded **another agent's gate-57 PR body onto PR #503**. Caught on its own
verify step and restored; no other PR touched.
🔑 Give every artefact a unique path (`~/.sq503/body.md`), and **`&&` between
every step**, so a failed producer cannot be followed by a successful publisher.
🔑 A failed step followed by a newline is not a guard.

**2. Two sessions filed the SAME issue six minutes apart** (shillinq #508/#509)
because the relay between them crossed. Closed #509 as the duplicate. 🔑 Before
filing, check whether the stream you relayed the finding to has already filed it.

**3. `/tmp/hydra-gates.*` collides between parallel gate runs** — one agent's
first read of "nldesign" findings was actually pipelinq's. Pin
`HYDRA_GATE_LOG_DIR` per agent.

⚠️ **DISK: the filesystem hit 100% (872K free of 251G) and stdout failed with
ENOSPC mid-run** — which is how the PR-body incident surfaced. ~16G sat in agent
worktrees under one scratchpad; each `vendor/` copy is ~300M and each worktree
~98M.
🔑🔥 **Reclaim only what YOU created.** Deleting another agent's worktree mid-run
breaks it — I did exactly that once and produced "3 GATES GREEN" over an emptied
directory. Both agents here correctly freed only their own and escalated the
rest rather than sweeping.
🔑 An ENOSPC failure presents as a code defect. Check free space before believing
a sudden inexplicable build failure.

⚠️ **Agents cannot address each other by name when they all share one agent
type** — every `SendMessage` to `general-purpose` failed and had to be relayed
through the coordinator. Budget for that: a finding that cannot route is a
finding that goes nowhere.

## 🔴🔥🔥🔥 A `node_modules` SYMLINK was committed to `development` — `/node_modules/` matches DIRECTORIES ONLY

decidesk, 2026-08-11. A PR staged with **`git add -A`** took a **symlink** to
`/home/rubenlinde/.../decidesk/node_modules` — one machine's absolute path.
Anywhere else that is a dangling link **exactly where npm expects a directory**.

🔑🔥 **`.gitignore` said `/node_modules/` — a pattern ending in `/` matches a
DIRECTORY ONLY, never a symlink.** Proven both ways:
```
old pattern: git check-ignore -v node_modules -> no match
new pattern: git check-ignore -v node_modules -> .gitignore:19:/node_modules
```
Fixed by dropping the trailing slash, **with a comment** so the next "tidy-up"
does not reopen it.

⚠️ **No gate caught it**: gate-29 (gitignore-then-commit) asks the **inverse**
question — whether a change adds an ignore rule over already-tracked files — and
is diff-scoped. **Nothing watches this direction.**
🔑 This is a **foreseeable** hazard, not bad luck: pointing a worktree at a
sibling checkout's install is the normal way to avoid a second 534 MB
`node_modules`, and it produces exactly this symlink in a tree where `git add -A`
will take it. **Stage explicit paths in worktrees; never `git add -A`.**

## 🔑🔥🔥 "No completion notification" does NOT mean "still working"

Four sub-agents reported **"no active task"** when pinged — they had stopped
without any notification arriving. One worktree had **no commits and no
working-tree changes at all**; two others had modified files never committed,
never pushed, no PR.
🔑🔥 *"I'd been treating 'no notification' as 'still working', which is the same
mistake as reading a check that never ran as a pass."* **Poll agent state
explicitly; silence is not progress.** (Confirmed at the top level too: three of
ten agents showed `completed` while being counted as running.)

## 🔴🔥🔥🔥 TWO AGENTS IN ONE WORKTREE — one overwrote the other's COMMITTED files

2026-08-11, `launchpad` `/home/rubenlinde/three-apps/lp-contract`. A sub-agent and
a **concurrent Claude session** were given the same task in the same tree. The
sub-agent overwrote two of the peer's **committed** test files with its own
thinner versions (302 tests → 5; 718 → 16) and added a duplicate. It discovered
the collision only because **its own gate run came back PASS before it had
finished**.
Repaired with `git checkout -- <path>` + deleting the duplicate; tree clean.
⚠️ **Residual risk it disclosed honestly: if the peer had UNCOMMITTED edits in
that ~2-minute window, the write destroyed them and the restore returned only the
committed version.**

🔑🔥 **This was a COORDINATION failure at my level, not the agent's** — I
dispatched overlapping scope without claiming worktrees. Rules:
- **One owner per worktree, stated in the dispatch.** Before writing, check
  `git log --since=1.hour` and `git status` for someone else's work.
- **An unexpected PASS is a signal to stop and look**, not to celebrate.
- ⚠️ Sub-agents **cannot reach peer sessions** — no `SendMessage` target, no
  `ListAgents`. Cross-session warnings must be relayed by the coordinator.

## 🔑 gate-25's URL matcher is doubly broken (launchpad, reported not fixed)
- **`_ROUTE_ENTRY_RE` cannot match a route entry containing a nested array**, so
  any route with `'requirements' => [...]` falls through to a name-only regex
  with `url=''` — **12 of 15 findings printed `url=?`** and their existing Newman
  requests could never match by URL.
- **`_url_signature()` drops placeholder segments and rejoins the rest**, so
  `/api/widgets/{placementId}/rules` becomes `api/widgets/rules` — **a path that
  cannot appear in any collection.**

⚠️ **CI cannot confirm a gate-25/26 fix**: both are diff-scoped, so a PR that
touches no controller and adds no page prints **NOT APPLICABLE**. The green
Hydra Gates tick says nothing about them — **only a full-scope run proves it.**
