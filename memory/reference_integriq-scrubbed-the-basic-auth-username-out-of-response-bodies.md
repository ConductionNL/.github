---
name: integriq-scrubbed-the-basic-auth-username-out-of-response-bodies
description: "integriq's CallService treated a basic-auth USERNAME as a secret and redacted it from response bodies, so with desk user 'stackiq' the field stackiqId reached the flow as ***REDACTED***Id (fixed 2026-10-01, integriq#2428)"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e41c3b4a-355a-4017-8780-efa9f001d0f0.md
  visibility: public
---

Found live on 2026-10-01 against a ServiceNow mock: the integriq source used `generic-basic` credentials with user `stackiq`. `CallService` scrubbed both halves of the login pair from response bodies before handing them to the flow, so every occurrence of the substring `stackiq` was replaced and the field name `stackiqId` became `***REDACTED***Id`. The mapping then silently found no id.

Fix (commit 55a81e161 in integriq#2428): only the password is scrubbed from bodies; the request log still drops the whole login pair.

**How to apply:** a secret scrubber that does substring replacement must only scrub values that are actually secret and long enough to be unique. If mapped fields go missing after a credentialed call, grep the raw step output for `REDACTED` before debugging the mapping.

Related: a private note
