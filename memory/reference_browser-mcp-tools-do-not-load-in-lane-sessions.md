---
name: browser-mcp-tools-do-not-load-in-lane-sessions
description: "On 5 Oct 2026 the browser-1/2/3 MCP tools failed with ECONNREFUSED in three live-pass lanes in a row while the playwright-mcp service was up; cause not found, and the shared service must not be restarted without Ruben"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Live passes 12, 13 and 14 (5 Oct 2026): the tools never loaded in the subagent sessions, though the service was active and :8931 answered. Each pass tested by API, occ and psql only and marked UI checks "not checked in a browser". Restarting playwright-mcp would wipe every session's browser state, so it was not done without Ruben.

**How to apply:** at the start of a live pass check whether the browser tools load; if not, say so up front and list which checks still owe a browser run.

Related: [[pkill-by-name-kills-other-sessions-runs]]
