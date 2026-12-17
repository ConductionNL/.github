---
name: declared-config-enforced-nowhere
description: "A config field can be declared in the schema, documented, echoed by the API and enforced NOWHERE — grep for who READS it, then set it to the restrictive value and watch the request succeed"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T22:58:23.962Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

`portal.authentication.modes` was in the register schema with a full
description, was returned by `/api/content/site`, appeared in the admin UI —
and **nothing anywhere read it**. Measured 2026-08-15 by setting a portal to
`{"modes":["digid"],"minTrust":"substantial"}` — no public mode at all — and
calling it anonymously:

```
/api/content/site           200
/api/content/menus          200
/api/content/pages          200
/api/content/page           200   <- full markdown BODY
/api/content/glossary       200
/api/content/contributions  200
```

🔴🔥🔥🔥 **Declaring the mode did nothing whatsoever.** Nothing in the schema,
the docs, the UI or the tests distinguished this from a working control.

🔑 **The two-step test for any declared policy field:**
1. `grep -rn "<fieldName>" lib/ --include=*.php` — who READS it? A field only
   ever *written* and *echoed* is decoration.
2. Set it to its most restrictive value on a live instance and make the
   request it should refuse. **Watch it succeed.** That is the finding.

## Designing the fix

⚠️ **THE DOOR IS PUBLIC, THE ROOMS ARE NOT.** The endpoint that publishes
*how to authenticate* (`site()` → title, theme, `authentication.modes`) must
stay anonymous or the private surface becomes **unreachable rather than
protected** — same reason a login page is anonymous. Gate what carries
content; never gate the door.

⚠️ **Fail closed to the CURRENT behaviour, not to refusal.** The schema said
"absent or unparseable configuration fails closed to public READ-ONLY", so a
portal that never configured auth keeps working. Otherwise the fix is an
outage filed as a security improvement, which is how it gets reverted.

⚠️ **Refusals must be `private, no-store`.** A refusal pooled at a CDN becomes
the answer every later visitor gets — including the ones who did sign in.

⚠️ **Distinguish "no credential" from "bad credential"** — 401 vs 403 for an
insufficient trust level: re-authenticating by the same means would loop, so
the status has to say the LEVEL is the problem.

🔑 **Assert EVERY call site, not a representative one.** The gate was five
methods; a miss on any single one is the whole leak.

🔑 **The pair, always**: a gate that refuses EVERYBODY passes every refusal
assertion while making the product unusable — the failure that looks exactly
like a working security control. Negative control here: stubbing the gate to
`return null` failed exactly the 2 refusal tests and passed the 3 permission
tests.

Related: [[publicpage-does-not-mean-anonymous]] ·
[[api-green-is-not-ui-green]] · [[sync-endpoints-db]] ("a guard
nobody has watched refuse is a guard nobody has tested").
