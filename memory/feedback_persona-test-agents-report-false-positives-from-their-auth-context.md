---
name: persona-test-agents-report-false-positives-from-their-auth-context
description: "Agentic persona testing (Softwarecatalogus, Feb 2026) kept reporting RBAC leaks that were the tester's own login or admin rights; Ruben ruled it a proof of concept, prone to false positives and negatives, never the verdict"
metadata:
  type: feedback
  node_type: memory
  hub: hub_patterns-tests-and-e2e
  harvested_from: prompts-2026-02.md
  visibility: public
---

In the Softwarecatalogus persona-agent test loop (2026-02-21 to 2026-02-24) the same "critical" findings came back run after run and were false:
- the security-officer agent reported municipality contact PII as public (#394) because it made the call while logged in (2026-02-24);
- an "RBAC leak" on contactpersonen (#105) came from testing with an admin or a user in several organisations (2026-02-24);
- failures were blamed on login while login worked in Ruben's own browser (2026-02-22, 2026-02-23);
- "0 results" on a new organisation is not a defect; 0 results right after adding something is (2026-02-22).

Ruben's rules for these suites:
- State in the results README that agentic testing is a proof of concept, prone to false positives and negatives, and a nice extra check, never something to rely on (2026-02-24).
- A visibility test needs an anonymous "bezoeker" persona for public checks, and for each "should see / should not see" claim a user with the right groups in the right organisation (2026-02-22, 2026-02-23).
- Never test with the default organisation; a setup script creates real leverancier, gemeente and samenwerking organisations with contacts, users and seed objects through the API (2026-02-22).
- URLs and credentials are parameters passed to the agents, not hardcoded in skills; agents record console errors and network timings (budget: under 500 ms, none over 1 s unless listed) (2026-02-22, 2026-02-24).
- Agents read client GitHub issues but never write to them (2026-02-21).

**Why:** a tester's own session decides what an RBAC check sees, so the finding described the tester, not the product.
**How to apply:** before acting on an access-control finding from an agent, check which user, groups and organisation made the call, and re-run it anonymously or as the intended role.

Related: a private note [[api-green-is-not-ui-green]]
