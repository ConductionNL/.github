---
name: a-denylist-rots-when-a-capability-is-renamed
description: "hermiq's governed CLI denied Task/TaskOutput/TaskStop but not the TaskCreate/TaskGet/TaskList/TaskUpdate surface that replaced them, and never denied SendMessage/ListAgents — the capability survived the rename while the denylist entry stopped matching; found by ASKING THE MODEL to list its tools"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-17T08:36:09.896Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

🔴🔥🔥 **A DENYLIST ROTS WHEN THE CAPABILITY IS RENAMED. The entry stops
matching; the capability does not stop existing.**

hermiq locks its governed CLI down with `--disallowedTools <builtins>`. Asked to
list its tools in a **governed** turn (2026-08-17), the agent returned **eight
built-ins** beside its four granted MCP tools:

```
ListAgents  ReportFindings  ToolSearch  SendMessage
TaskCreate  TaskGet  TaskList  TaskUpdate
```

`Task`, `TaskOutput` and `TaskStop` **were** denied. The `Task*` CRUD surface that
superseded them was not. The denylist looked maintained and was three names
behind.

🔑 **`SendMessage` + `ListAgents` is the serious pair**: together they let a
governed agent enumerate other agents/sessions on the host and message them
directly — fan-out that passes no grant, no approval gate, no redaction, i.e.
around the entire point of the transport.

## The instrument, which is the reusable part

🔑 **ASK THE MODEL TO LIST ITS TOOLS.** That is the cheapest possible audit of a
tool boundary and it reads the *effective* surface, not the declared one. Source
proves a tool is denied in a list; only the running model shows what survived.
**Re-run it on every CLI version bump** — that is precisely when a denylist rots.

## Verify BOTH directions — over-denying fails silently

Denying too much here is invisible: `--tools ""` and denying `ToolSearch` both
yield "I have no such tool" with **exit 0 and empty stderr**, which looks like a
broken endpoint rather than a self-inflicted flag. So the fix needs a **positive
control**, not just an absence check:

| Direction | Check |
|---|---|
| Not too little | built-in surface 8 → **1** (`ToolSearch` alone) |
| **Not too much** | `readDocument` still returns the REAL document line |

⚠️ **`ToolSearch` must stay ALLOWED.** The CLI **defers** MCP tools — they are not
in the initial toolset and the model loads them on demand *through* ToolSearch.
Deny it and every governed MCP tool becomes unreachable while `tools/list` still
serves them and nothing errors.

Its containment is now **tested, not asserted**: asked to search
`"bash shell file write network browser playwright n8n google"` it returned ONLY
the agent's own two granted hermiq tools — `--strict-mcp-config` really does bound
it to the one named server.

## Why a denylist at all (do not "harden" this)

`--tools ""` reads like the stronger boundary and the spec originally demanded it,
but `--tools` selects from the BUILT-IN set and **excludes MCP tools entirely** —
`--tools ""` yields no tools at all and `--allowedTools` does not rescue them. The
denylist is the deliberate choice; the container hardening (no default route off
the egress allowlist, read-only fs, no mounts, non-root) is the backstop that
bounds its known gap.

See [[a-tool-has-two-names-and-the-ui-shows-the-wrong-one]],
[[or-empty-authorization-block-is-open-omission-closes]].
