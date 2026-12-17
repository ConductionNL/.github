---
name: pkill-by-name-kills-other-sessions-runs
description: "A subagent's `pkill -9 -f playwright` killed another session's e2e run and the shared playwright-mcp service (2026-09-11). Kill by PID only."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-16T09:27:29.274Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

# `pkill -f <name>` on this machine kills other sessions' work

**What happened (2026-09-11).** A subagent of mine stopped its own contaminated
Playwright run with `pkill -9 -f "playwright"`. That pattern matched EVERY
Playwright process on the machine:

- **the shared `playwright-mcp` systemd service**, which every session's browser
  tools connect to (systemd restarted it, so it recovered);
- **another session's e2e run** in `~/memcap-work/dossiq-e2e-deelzaak`, 6 tests
  against :8080, which died right after "Running 6 tests using 1 worker".

The second is the dangerous one. That session's wait loop saw the process exit
and will have reported the run FINISHED, so it holds a truncated log that reads
like a result. It could merge on it. I had to warn all eight peer sessions because
the checkout does not say which session owns it.

**Why:** many sessions share one WSL machine and one process table. A name
pattern is not scoped to you. `-f` matches the full command line, so it also
hits wrappers, services and anything with the word in a path.

**How to apply:**
- Kill by PID only: record `$!` when you start a background run, or find your
  own PIDs by filtering on YOUR clone's path (`pgrep -f "memcap-work/<my-clone>"`)
  and read the list before killing.
- Never `pkill`/`killall` by a tool name (`playwright`, `php`, `node`, `chrome`,
  `phpunit`). Other sessions are running all of them right now.
- Put this in every subagent brief that runs e2e or long processes. The agent
  that did this had been told to tear down only its own CONTAINERS, and
  generalised correctly to containers but not to processes.
- If it happens anyway: warn the other sessions (ListAgents, message each with a
  self-contained first line naming the checkout), because the victim cannot tell
  a killed run from a completed one.

**The victim's log keeps GROWING after the kill, and that is the worst part
(2026-09-16).** A lane ran `pgrep -f 'composer check:strict'` and killed 12 PIDs
workspace-wide at 09:05. My `check:strict` in `build-configdeploy` lost its
PARENT at 09:05, but composer's children inherited the log fd and kept writing
until **09:50**. So the log looked alive for 45 minutes, and the tell was not
the mtime: it was the **missing final line**. I had wrapped the run as
`composer check:strict; echo "STRICT_EXIT=$?"`, and `STRICT_EXIT=` never
appeared, which is the only reason I did not read a half-finished phpmd stage as
a pass.

Two rules out of that:

- **Print a sentinel AFTER the command and require it.** `; echo "EXIT=$?"` per
  stage. A killed run has no sentinel; a finished one always does. mtime,
  "process gone" and a plausible-looking tail all fail to separate them.
- **A rerun in the same clone can overlap the zombie.** I started a replacement
  run at 09:12 while the dead run's children were still analysing the same tree
  until 09:50. Both shared `/tmp/phpstan` and `~/.pdepend`
  ([[shared-analyser-caches-lie-under-parallel-lanes]]), so the replacement's
  numbers were unusable too and had to be thrown away a second time. Before
  rerunning, list what is actually running **in your clone** by reading
  `/proc/*/cwd` (never `pgrep -f` by tool name), and wait for it to be empty.

Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]] (same class:
shared state that looks private) · [[shared-analyser-caches-lie-under-parallel-lanes]].

**Merged from [[pkill-by-name-kills-other-sessions-runs]]:** `pkill -f \"playwright test\"` matched ANOTHER session's run on the same host; printing the process list in the SAME command showed me whose it was only after it was already dead

**This box runs several agent sessions at once, and `pkill -f <pattern>` does
not know that.** On 2026-09-02 a `pkill -9 -f "playwright test"`, meant to clear
my own stale run, killed a run from `/home/rubenlinde/gate19-worktrees/dossiq-removals`
executing `cases-crud.spec.ts` + `task-management.spec.ts` against :8614.

🔑 **The inspect and the kill must be SEPARATE commands.** I did run `pgrep -af`
first, but in the same compound command as the `pkill`, so its output reached me
only after the kill had executed. The check was theatre.

```bash
# 1. Look. Stop. Read the CWD of every match.
pgrep -af "playwright test"

# 2. Only then, and ideally by PID rather than pattern.
kill -9 <pid>
```

⚠️ **A pattern that looks specific is not.** `"playwright test"` reads like it
names my run; it names every run on the host. The same applies to `pkill -f
chromiumdev_profile`, `node`, `webpack`, `npm run build`.

🔑 **Tell the owner immediately and quote the command to restart.** A killed
Playwright run leaves a half-written report and orphaned browsers, so it looks
like a flaky suite rather than an external kill, and the owner will otherwise
spend the next hour debugging their own tests.

Related shared-host hazards: the checkout itself is shared
([[a-parallel-session-orphaned-my-commit-in-a-shared-checkout]]), and
so are the dev containers
([[verify-a-fix-against-the-shared-container-without-touching-it]]).
