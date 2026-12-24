---
name: an-expired-jira-token-reports-404-and-empty-search-not-401
description: An expired Jira API token makes issue GETs answer 404 "Issue does not exist" and search/jql answer an empty isLast:true page, so a dead token reads as deleted issues
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

🔴🔥 **AN EXPIRED JIRA TOKEN DOES NOT SAY 401 ON THE ENDPOINTS YOU ACTUALLY USE.**

2026-09-09, mid-session, the token minted 2026-09-01 expired. What each endpoint
then reported:

| endpoint | with a dead token |
|---|---|
| `GET issue/43017` | **HTTP 404 `{"errorMessages":["Issue does not exist..."]}`** |
| `GET search/jql?jql=id in (...)` | **HTTP 200 `{"issues": [], "isLast": true}`** |
| `GET myself` (`wc.jira_check_auth`) | HTTP 401, with the real message |

So the two endpoints that carry the data both report a credential failure as an
absence of data. I had resolved `REGISTERS-504..507` from the SAME query an hour
earlier; the second run returned 0 issues and I nearly recorded that ~50 issue ids
Tempo still references had been deleted.

🔑 **CALL `wc.jira_check_auth(creds)` BEFORE ANY jira_search OR issue GET, and
treat an empty result set as suspect until it has passed.** An empty search is
indistinguishable from an unauthorised one at the call site. Same class as
[[a-red-e2e-job-that-never-started-playwright]] and the rest of [[hub_ci-lies]]:
a check that could not run looks exactly like one that found nothing.

⚠️ **Tempo uses a SEPARATE token** (`TEMPO_API_TOKEN`) and was unaffected, so every
hours figure stayed sound while Jira metadata went dark. Do not assume one dead
credential means the run is worthless: name which half died.

⚠️ **The token lasted 8 days** (minted 09-01, dead 09-09) against the toolkit's
monthly cycle, so expect to re-mint at
https://id.atlassian.com/manage-profile/security/api-tokens on most runs.
