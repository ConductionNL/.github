---
name: a-full-disk-stalls-agents-with-no-visible-error
description: "A 100% root filesystem stalls every agent silently — npm reports ENOSPC as TAR_ENTRY_ERROR under 40 deprecation lines, and the only visible symptom is agents running `du` instead of producing work"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-29T17:29:34.861Z
  hub: dev-environment
  visibility: public
---

2026-08-29, during a 19-app dependency rollout. Two agents produced **zero PRs**
for twenty minutes. Nothing reported an error to me. The only tell in the
background-task list was that they had started running `du` — which is not a
thing a bump agent should be doing.

    df -h /   ->  239G used, 2.7M avail, 100% full

**Why it is invisible.** npm surfaces `ENOSPC` as `TAR_ENTRY_ERROR` buried under
~40 lines of deprecation warnings and exits 1 — which reads as a dependency
conflict, not a full disk. An agent hitting it reports "npm install failed" and
starts investigating the wrong thing. `git clone` fails just as quietly.

**What filled it.** 19 apps × a full `npm install` tree at 0.5-1.5G each. Agents
clone, install, open a PR, and move on — leaving every tree behind.

## The fix, and the working pattern

Free space first (this recovered 2.7M -> 9.0G):

- delete clones belonging to agents that have FINISHED (check the task list first)
- `npm cache clean --force` — it regrows to ~1.2G over a long run
- `docker image prune -a -f` — but only unused images; ours were mostly in use
- `node_modules` you created yourself: regenerable, and the app keeps serving its
  already-built `js/`

Then change how the agents work. Per app: **clone -> install -> verify -> PR ->
`rm -rf` that clone** before starting the next. Tell them to `df -h /` before each
clone and to STOP and report the boundary if free space drops under ~2G — a
partial run whose limit you know beats a full run that dies halfway.

⚠️ `cd` out of a directory BEFORE `rm -rf`-ing it. Deleting your own cwd leaves
the shell broken: every later command fails with *"cannot access parent
directories"*.

## Two things not to do

**Do not delete another session's scratchpad.** Several sessions share
`/tmp/claude-1000/...`; each has its own UUID directory and its clones may be in
use. Only clear your own.

**Do not delete the user's workspace `node_modules`.** There is ~5G of it across
`workspace/server/apps-extra/*` and it belongs to their environment, not yours.
The exception is one you created yourself in this session — say so when you do.

Related: [[snap-gh-cannot-see-tmp-at-all]] — the other reason a `/tmp` clone
wastes an agent's time.

## It can also look like a CODE bug (2026-09-11)

At 100% (532 MB free), the nextcloud-vue Playwright harness rendered its
DEFAULT branch for a new `?ncproxy=1` gate, so both new specs failed with
"element not found" and the snapshot showed the icon-picker page. The code was
fine: Vite could not write its transform cache and served stale output. The
first honest signal was a `cat: write error: No space left on device` from an
unrelated debug script.

🔑 When a harness or build behaves IMPOSSIBLY (a branch you can see in the
source never renders), run `df -h /` before debugging the code. Freed 2.6 GB
safely with `rm -rf ~/.npm/_cacache` and my OWN clones' build output; the
other ~67 GB in `~/memcap-work` were other sessions' clones touched the same
day, many with unpushed commits, so they are not mine to delete.
