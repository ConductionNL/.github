---
name: a-rate-limit-kills-subagents-mid-task
description: Hitting the per-model usage limit terminates every running subagent mid-task with HTTP 429; their uncommitted work survives only if they commit and push after every step
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

On 2026-09-08 three subagents died at once with `rate_limit HTTP 429 ... reached your Fable limit`. Each was mid-implementation. What survived was exactly what had been committed: the one that committed after its first file kept that file, the two that were still editing lost nothing only because the working tree persisted on disk.

**Why:** the limit is per model and account-wide, so it takes down every agent in flight simultaneously, not one at a time. Switching the main session's model (`/model opus[1m]`) does not resurrect the dead agents; they must be re-dispatched.

**How to apply:** write "COMMIT AND PUSH AFTER EVERY TASK" into every long subagent brief, and on resume always read `git status`, `git diff` and `git log origin/<branch>..HEAD` before assuming anything landed. Related: [[a-wsl-reboot-wiped-tmp-and-four-agents-unpushed-work]].

## The recovery sweep, after a weekly limit killed 13 lanes at once (2026-09-19)

Bigger version of the same event: a **weekly** limit (not per-request) killed all 13
lanes in one second, mid-task, and the account had to be switched. **Not one lane had
opened a PR.** But the clones were all still on disk, so most of the work was there.

The sweep that recovers it, run from the clone farm root:

```bash
for d in */; do
  [ -d "$d.git" ] || continue
  br=$(git -C "$d" rev-parse --abbrev-ref HEAD 2>/dev/null)
  case "$br" in main|development|beta|HEAD|"") continue;; esac
  dirty=$(git -C "$d" status --porcelain 2>/dev/null | wc -l)
  ahead=$(git -C "$d" rev-list --count origin/development..HEAD 2>/dev/null)
  [ "${dirty:-0}" -gt 0 ] || [ "${ahead:-0}" -gt 0 ] && echo "$d $br ahead=$ahead dirty=$dirty"
done | sort
```

It recovered 8 complete dossiq phpmd commits and a complete openregister IDOR fix
(both pushed within minutes), from clones whose lane was dead. Do this BEFORE
re-dispatching anything, or a relaunched lane starts from `development` and silently
redoes hours of work that was sitting one `git push` away.

🔑 **`ahead>0` is recoverable; `dirty` needs reading, not pushing.** The dossiq lane's
dirty file was a **517-line deletion whose extracted class was never created**, and
`php -l` said "No syntax errors detected". A half-done refactor LINTS FINE. Read the
diff and check the replacement exists; discard rather than ship. Same trap as
[[a-mutation-that-reddens-the-setup-line-proves-nothing]]: the cheap
instrument answers a question you did not ask.

Also: the dead lane's clone is free the moment it dies, which is the one exception to
[[clean-and-pushed-does-not-mean-idle]] — but confirm the agent is really
dead (a task notification saying `failed`), not merely quiet.

## Addendum 2026-09-25: a DNS outage does the same, and incremental writes are the defence
A network outage (`EAI_AGAIN`, "Can't reach the API server") killed five of eleven running agents in the learniq competitor round at once, plus the safety classifier for Bash in the main session. The agents briefed to "write the output file after finishing EACH area" lost at most one area: the care/SWV column file was complete on disk, the Gibbon lane had its code census and 23 screenshots, and the resumed Sonnet agents were told to `cat` their own partial files first. The one agent that wrote only at the end (big tech portals) lost everything. 🔑 Put "write after every unit of work" in every research brief, and resume by pointing the new agent at the partial file rather than restarting.


**Addition 2026-09-29 21:15:** a usage-limit kill is NOT fleet-wide every time. On 29 Sep 21:00 ten of thirteen lanes died and three kept running; I relaunched all thirteen and put a second agent on three live clones. Before relaunching after any kill: `ListAgents`, and relaunch only the repos whose lane shows killed or failed.

## 2026-10-05: a lane that fans out to its own writers burns the session budget for everyone
Four spec lanes, one of which spawned four writer subagents of its own: nine agents on Opus hit the session
limit within the hour and every one died mid-write, leaving ~25 change folders uncommitted (13 complete).
Recovery: commit and push the partial work on each lane's branch FIRST (a WSL restart wipes uncommitted
files), then relaunch with **no sub-subagents** and **commit + push after every completed unit**, so a kill
loses at most one unit. Put both rules in the brief; a lane will fan out on its own if it thinks it helps.

- Not every lane dies in a kill (29 Sep 2026 about 21:40). After a session limit and an account switch, three lanes had survived. I relaunched fresh lanes on all repos anyway, so for about a minute two agents shared each of those clones.
- An old lane shown `completed` also woke on a leftover background check inside its successor's clone.
- Run ListAgents first and relaunch only dead lanes. Stop a completed predecessor that still has background jobs before its successor starts. Read dirty trees before committing them: a blind wip commit in seven worktrees held only a dependencies symlink.
