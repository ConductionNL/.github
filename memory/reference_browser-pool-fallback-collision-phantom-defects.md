---
name: browser-pool-fallback-collision-phantom-defects
description: "Two parallel test agents falling back onto the SAME browser MCP instance fabricate convincing phantom defects (route hijack, wrong page content) — verify anomalies on a quiet browser before filing"
metadata:
  node_type: memory
  type: reference
  originSessionId: c33236ae-3f5a-4d77-9f87-59fed40167c9
  modified: 2026-07-27T00:51:30.559Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

2026-07-27 spectr e2e: two sweep sub-agents were assigned browser-2 and
browser-7, but **browser-7's MCP tools weren't registered in the session, so
the pool-fallback rule put BOTH agents on browser-2** — one shared Playwright
page object. Result: highly convincing phantom defects, reported
independently by both agents:

- "Route hijack / SPA self-navigates every 10–40s to other routes" — each
  agent was watching the OTHER agent navigate.
- "Marketplace page renders the Requirements view (wrong h1)" — snapshot
  taken after the other agent navigated.
- "Tenders shows No items found despite 98k rows" — mid-navigation state.
- Transient `Failed to fetch` on collection load — fetch aborted by the
  other agent's navigation.

All four evaporated on a quiet browser (marketplace/tenders rendered
perfectly; a 30s URL soak on /laws stayed put). One anomaly SURVIVED
re-verification and was real (openregister#2157: 502 on non-numeric id
against integer-pk dbal table).

**Why:** Before spawning parallel browser agents, verify the target MCP
instances actually exist in the session (a fallback silently converges
agents onto one browser). **How to apply:** Treat any cross-page anomaly
from a parallel sweep (route changes, mismatched headings, phantom empty
states) as suspected collision; re-verify on a quiet browser before filing.
Note "No items found" can also legitimately render briefly before data
arrives — re-check after a wait.
