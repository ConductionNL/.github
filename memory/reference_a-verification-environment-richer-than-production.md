---
name: a-verification-environment-richer-than-production
description: "My dev stack had an active organisation and the CI runner did not, so a half-fix that resolved the ACTIVE organisation went green locally and shipped the original defect"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥 **A VERIFICATION ENVIRONMENT THAT HAS MORE STATE THAN THE REAL ONE PROVES THE WRONG THING.** The test does not fail; it is answered by state production will not have.

2026-08-28, openregister `SchemaFlowImportListener` (#3005 → #3007). Every flow read is organisation-scoped, so a flow stored with `organisation = NULL` is invisible in `/api/flows`: it cannot be opened, so it can never be adopted, while sitting intact in the table. I fixed it with `getActiveOrganisation()`.

```
isolated dev stack (a user had logged in) -> active org EXISTS -> e2e 6 passed
CI runner (install + occ maintenance:repair, NO session) -> active org NULL -> flow invisible -> e2e FAILED
```

🔑 **A schema import runs during install and `occ maintenance:repair`, where there is NO USER SESSION.** `getActiveOrganisation()` is null there by definition. The correct call is **`getOrganisationForNewEntity()`** — what every ordinary object save already makes, which falls back to the DEFAULT organisation precisely for session-less callers.

🔑 **Ask what the code needs, then ask whether the runtime it ACTUALLY runs in supplies it.** "Active organisation" is a *session* concept; a repair step has no session. The mismatch is visible in the names alone, before any test runs.

⚠️ **The unit tests could not have caught it, because the double answered a real value from `getActiveOrganisation()` — so both spellings passed.** Fixed by having the double return **null** from that method, which is what the real one returns in the situation under test. A double should model the ENVIRONMENT THAT BREAKS YOU, not the one that agrees with you → [[a-fake-validates-the-query-you-wrote]].

🔑 **The e2e was right both times.** Its first run found the missing organisation; its second, in a poorer environment, found that the fix only worked in a rich one. An e2e that runs in ONE environment tests that environment. See also [[a-scratch-dir-probe-omits-the-repo-config-that-decides-the-answer]] — same shape, opposite direction: there the probe was POORER than the repo and invented failures.
