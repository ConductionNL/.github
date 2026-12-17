---
name: a-tool-has-two-names-and-the-ui-shows-the-wrong-one
description: "MCP tools carry a dotted mcpId AND an underscored name alias; hermiq's agent editor shows the underscored form while ToolGrantResolver matched only the dotted one, so a grant copied from the UI resolved to zero tools — silently"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-16T23:04:09.114Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥🔥 **A TOOL HAS TWO NAMES, AND THE SURFACE AN OPERATOR COPIES FROM SHOWS THE
ONE THAT DOES NOT WORK.**

`McpProviderBridge` emits both, deliberately — some models reject dots in a
function name:

```
mcpId : pipelinq.lead.get     (dotted, the raw id)
name  : pipelinq_lead_get     (underscored alias)
```

- `AgentsController::tools()` → hermiq's own `ToolRegistry` returns the
  **UNDERSCORED** name. That is what the agent editor shows.
- `ToolGrantResolver::descriptorsById()` indexed `mcpId ?? name` — **dotted only** —
  and `expandGrant()` returns an exact grant **verbatim**, so an underscored grant
  stayed underscored and every downstream comparison missed.
- `ToolRegistryFacade::functionIsWhitelisted()` accepts **either**. So the two
  halves of the system disagreed about the id space.

**Measured 2026-08-17:** an agent granted three underscored ids reported it had no
tools whatsoever, and `/api/agents/{id}/tool-catalog` agreed — `granted: 0`. Same
ids in dotted form: works. Cost about an hour.

⚠️ **It degrades SILENTLY and PARTIALLY.** `resolvesToNothing()` raises only when
EVERY grant misses, so a half-underscored list quietly loses just those tools —
no error, no log, and the agent simply behaves as if the capability does not
exist.

**Fix (shipped):** index BOTH aliases, and canonicalise every match to the
descriptor's primary id, so the resolver and the facade share one id space.

## The general shape

🔑 **When two components each accept "either form", check they RETURN the same
one.** Tolerant matching on both sides hides a disagreement until something
compares two resolved values instead of matching a value against a set.

🔑 **Look at what the UI hands the operator**, not only at what the API accepts. A
copy-paste path is a contract.

## Sibling trap found the same day

🔴 **THE MODEL CANNOT KNOW ITS OWN UUID.** Tools that need the calling agent's
identity read `arguments['agentId']` — which on the governed MCP transport the
MODEL would have to supply. It cannot, so `requestToolAccess` was refused with
"an access request must come from an agent". The run token already binds the run
to an agent; `McpRunController` now stamps it into the arguments, **overwriting
rather than defaulting** — a model-supplied `agentId` would otherwise let one
agent act as another.

See [[or-empty-authorization-block-is-open-omission-closes]],
[[declared-config-enforced-nowhere]].
