---
name: jira-answers-404-not-401-so-a-dead-token-reads-as-an-untagged-year
description: An expired Jira API token makes every issue read return 404, so a WBSO urenstaat reported 0 attributed hours and all hours unattributed as a clean run
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

Jira answers an **unauthorised** issue read with **404 Not Found**, not 401. So an
expired `JIRA_API_TOKEN` is indistinguishable from "that issue does not exist".

On 2026-09-01 the first `wbso_urenstaat.py` run printed a complete, well-formatted
report: 0 hours on all four RVO projects, every hour "niet toegerekend". It read as
*nobody tagged anything this year*. The truth was that the token was dead and no
field could be read at all. `/rest/api/3/search` also answered **410 Gone** because
Atlassian removed it; the replacement is `search/jql` with `nextPageToken`.

🔑 **`/rest/api/3/myself` DOES answer 401.** It is the only cheap probe that
distinguishes the two. `wbso_config.jira_check_auth()` calls it before any bulk
read and raises with the token-renewal URL.

🔑 Second guard, worth copying: **if 0 of N issues resolve, raise instead of
reporting zero.** A permission problem and an untagged year produce the same
number; only the ratio tells them apart.

Same family as [[would-the-instrument-say-the-same-thing-if-it-were-broken]] —
ask what the instrument would print if the thing were broken. Here: exactly this.

## The sibling trap, same day, same script

`search/jql` **omits the entire `fields` object** when none of the requested
fields exist on an issue. Asking only for `customfield_10038` + its clones made
17 ISO-project issues come back as `{id, key}` with no `fields` at all,
which is indistinguishable from "cannot read this issue". I first labelled them
*unreadable*; they were simply **untagged**.

🔑 **Always request a field every issue has (`summary`) alongside the ones you
care about.** Then `fields` is always present, and a missing key genuinely means
the field is not set.

