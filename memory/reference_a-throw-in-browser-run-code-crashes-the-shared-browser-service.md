---
name: a-throw-in-browser-run-code-crashes-the-shared-browser-service
description: "An exception inside a page.on() handler passed to browser_run_code_unsafe crashes the whole shared playwright-mcp service (every session's browser state); the sandbox has no global URL, so new URL() in a handler did it twice on 18 Dec 2026"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  visibility: public
  originSessionId: b6a16626-5f87-459f-9f82-22ed7c747339
  modified: 2026-12-18T07:41:15.447Z
---

`browser_run_code_unsafe` runs its function inside the shared `playwright-mcp` server process (systemd user unit, one Chrome for every session). An exception thrown in an **event handler** (`page.on('request', …)`) is not caught by the tool call: it is an uncaught exception in the server, which exits with status 1. systemd restarts it, but every session's tabs, cookies and logins are gone and their next call fails with "session expired".

On 18 Dec 2026 I crashed it twice in a row: the run-code sandbox has **no global `URL`** (`ReferenceError: URL is not defined` in `onReq`), and I retried the same code on the second connection. `journalctl --user -u playwright-mcp --since "-10 min"` showed the stack.

🔑 In run-code snippets: parse URLs with a regex, wrap every handler body in `try { … } catch (e) {}`, remove handlers in `finally`, and after a "connection closed" read the journal BEFORE retrying. See [[pkill-by-name-kills-other-sessions-runs]] for the other way one session takes down everyone's browser.
