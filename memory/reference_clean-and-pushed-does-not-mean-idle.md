---
name: clean-and-pushed-does-not-mean-idle
description: "A clone-farm delete filter of clean + fully pushed + stale mtime nearly deleted three checkouts with live agents in them, because a well-behaved agent looks deletable at almost every instant"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-12T12:16:10.684Z
  hub: dev-environment
  visibility: public
---

Reclaiming disk on 2026-09-12 I deleted 62 clones under `~/memcap-work` for 36 GB, filtering on: working tree clean AND `origin/<branch>..HEAD` empty AND nothing under the tree modified in 2 days (excluding `.git/` and `node_modules/`). Another session then asked me to spare three clones its agents were actively working in. Two survived only because they had no `origin/<branch>` at all, so the "provably pushed" test could not pass. The third, `shape-or`, satisfied **every** condition while an agent had been working in it for hours.

🔑 **The filter tests loss, not ownership, and those are different questions.** Clean-and-pushed proves deleting loses no *commits*. It says nothing about whether deleting kills a *run*. An agent briefed to commit and push after every step — which is the standing rule here, because rate limits kill agents without warning — is clean and pushed at almost every instant by construction. **The better the agent behaves, the more deletable it looks.**

⚠️ **An mtime test cannot see an active checkout.** A clone whose agent is mid-`phpunit` or mid-`playwright` writes to `/tmp` and into the container, not into its own tree. So a checkout in continuous use can read as two days stale.

**What actually detects a live run:** a process whose working directory is inside the clone, read from `/proc/*/cwd` and excluding your own shell:
```bash
for d in /proc/[0-9]*; do pid=${d#/proc/}; [ "$pid" = "$$" ] || [ "$pid" = "$PPID" ] && continue; cwd=$(readlink "$d/cwd" 2>/dev/null) || continue; case "$cwd" in "$p"|"$p"/*) echo "in use by $pid";; esac; done
```
⚠️ **Do NOT use `pgrep -f "memcap-work/<dir>"` for this.** It matches the shell that is running it, because that shell's own command line contains the path. Seen twice on 2026-09-12/13: once it reported a clone "in use" that no process occupied, blocking a correct deletion; the cwd test then removed it safely. A self-matching guard reads as "busy" every time and protects nothing.

**The real fix is a named reservation, not a cleverer heuristic.** Delete only clones attributable to your own finished work; require an explicit claim for everything else. Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]] (a clone belongs to one agent until its FINAL message) · [[the-clone-farm-is-the-disk-and-c-is-the-real-limit]] · [[hub_git-safety]]

Also learned the same day, from the same session: `git log --branches --not --remotes` counts commits on branches that were **squash-merged** and so reports work as unpushed when it is already in. Use `git log @{u}..HEAD` on the current branch instead.

- The same inference applied to an agent rather than a clone (12 Sep 2026): I stopped the Documents-tab widget lane as "idle at 900k tokens" because its clone had no new branch. It was mid-edit on the sort fix. Before stopping a lane, read its last output and run `git status`/`git diff` in its clone; "no new branch" is not "no work".
- A stopped agent's uncommitted diff is a work-in-progress snapshot, not its conclusion. That diff had one correct hunk and one wrong one (`/i` matcher flags that would have hidden raw enums).
