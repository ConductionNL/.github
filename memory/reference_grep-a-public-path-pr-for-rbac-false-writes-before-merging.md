---
name: grep-a-public-path-pr-for-rbac-false-writes-before-merging
description: Before merging any PR that touches a PublicPage/webhook path, grep its diff for saveObject/createObject with _rbac false; Ruben rejected that bypass (ADR-099)
metadata:
  type: feedback
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---
On 2026-10-05/06 Ruben ruled twice that a public request path (portal, webhooks) must not WRITE to OpenRegister with `_rbac: false` / `_multitenancy: false`: writes run as a configured service account (`setVolatileActiveUser`, restored in `finally`, 503 when missing); only config/lookup READS may skip RBAC. I still merged pipelinq#2169 (SMS webhook) with `saveObject(... _rbac: false)` because the lane's report said "system-scope reads and writes" and I read past it; the WhatsApp PR #2174 showed the same and was caught, both then reworked.

**Why:** a signature check authenticates the caller, not what it may write; a blanket bypass on writes is the system write from a request path that ADR-099 forbids.

**How to apply:** before merging a PR that touches a `#[PublicPage]`, webhook or portal path, run `gh pr diff <n> | grep -nE "saveObject|createObject|updateObject|_rbac|SYSTEM_SCOPE|runAsSystem"` and read every write. Any write with RBAC off from a request path: stop and ask Ruben. Put this check in lane briefs for public paths. Related: [[ocs-middleware-turns-a-403-into-http-200]].

**Never chain the grep and the merge in one command (2026-10-09, twice in a day: pipelinq #2213, openregister #4497).** `grep ... ; gh pr merge ...` merges whatever the grep prints, so the check is decoration. Run the grep, READ the hits, then merge in a separate call. Both hits were harmless (a doc sentence; a read-only slug lookup in a cache listener), which is luck, not process.
