---
name: inline-find-is-bfs-and-fails-relative-dates-silently
description: In the Claude Code Bash tool `find` is a shell function that runs bfs; bfs rejects -newermt '-3 days', and with 2>/dev/null a safety check fails OPEN
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

In the Bash tool's shell, `find` is a function (from the shell snapshot) that runs `bfs`. bfs only accepts ABSOLUTE timestamps for `-newermt` (2026-10-06T13:05), so `-newermt '-3 days'` errors. Scripts run as `bash script.sh` do NOT inherit the function and get GNU /usr/bin/find, which accepts relative dates. So the same line behaves differently inline and in a script.

2026-10-05 keepiq disk cleanup: the "repo untouched for 3 days" guard ran inline as `[ -n "$(find "$idx" -newermt '-3 days' 2>/dev/null)" ] && skip`. bfs errored, stderr went to /dev/null, the test read empty = "not recent", and 91 node_modules/vendor folders were deleted without the age guard (mount and cwd guards did work). Rebuildable, no git work lost, but other sessions' builds may have hit missing deps. Found the next day when a different inline find printed the bfs error.

**How to apply:** in any safety check, call `command find` (or /usr/bin/find), or use absolute dates (`date -d '-3 days' -Iseconds`). Never send a GUARD's stderr to /dev/null: a guard that errors must stop the action, not pass it ([[hub_ci-lies]]: a check that did not run looks like one that passed).

Second bfs trap (2026-10-16, harvest session a754bd16): bfs also chokes on a start path that begins with `-`, such as the Claude project dirs `-home-rubenlinde-...` under `~/.claude/projects`; it reads the name as an option. Prefix such paths with `./` (cd into the parent first) or use `command find`.
