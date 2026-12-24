---
name: tables-mcp-support-in-scope-via-context-agent
description: MCP support is in the Tables 3.0 App builder scope since 18 Dec 2026 (Frank wants it); it is built as api/2 tools in nextcloud/context_agent, not as an MCP endpoint in Tables
metadata:
  type: project
  hub: hub_programmes
  visibility: public
---
Since 18 Dec 2026 MCP support is in the Tables 3.0 App builder scope. Ruben pulled it in because Frank wants it; before that the scope docs listed "MCP hints" as out of scope. It is planned for 3.0 but may move past the 15 Jan 2027 freeze.

**Decisions (Ruben, 18 Dec):**
- **Where:** extend the Tables tools in nextcloud/context_agent (`ex_app/lib/all_tools/tables.py`). Context Agent is Nextcloud's official MCP server (server#53211, closed as completed, served via `mcp_server.py`/FastMCP). It already has 12 Tables tools on api/1. No MCP endpoint inside Tables itself.
- **Tools:** read and write rows, and also build applications (applications, pages, widgets, menu, export). Every tool carries context_agent's annotations: impulse, reversibility, destructive, item_count and confirmation_display.
- **Generic OpenAPI tools:** context_agent's `openapi.py` skips apps that have a curated module. Tables has one, so its api/2 endpoints never become tools automatically.

The issue draft is at Downloads `tables-mcp/issue.md`, for Ruben to post on context_agent and link from nextcloud/tables#3419. The scope is recorded in the shared folder: Plan/01, Plan/02 and Plan/18 (the functionalities table).

Related: [[nextcloud-tables-gets-federated-stores-after-buildiq-parity]], [[tables-issue-prototypes-in-the-pool]].
