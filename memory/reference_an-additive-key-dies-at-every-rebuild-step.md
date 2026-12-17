---
name: an-additive-key-dies-at-every-rebuild-step
description: A new descriptor key must be forwarded at EVERY step that rebuilds the descriptor from a fixed key list — four correct steps were beaten by one un-named copy
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T10:39:40.176Z
  hub: evergreen-refs
  visibility: public
---

🔴 **AN ADDITIVE KEY DIES AT EVERY STEP THAT *REBUILDS* RATHER THAN *FORWARDS*.**

2026-08-19, adding `subject`/`action` to `#[McpTool]`. I changed:

1. `McpTool` — two new optional promoted properties. ✅
2. `AttributeToolScanner::buildDescriptor()` — forwarded additively. ✅
3. `McpProviderBridge::PASSTHROUGH_KEYS` — **already listed both.** ✅
4. `ToolRegistryFacade::describeTools()` — already read them. ✅

The live endpoint still reported `None/None`.

The culprit was `AttributeToolProvider::getTools()`, which does:

```php
$descriptor = ['id' => …, 'name' => …, 'description' => …, 'inputSchema' => …];
// … then copies only HINT_KEYS and 'scope'
```

It **rebuilds from a fixed key list**, so anything not named there is dropped
silently. **One un-named copy step beat four correct ones.**

🔑 **Before adding a key to a descriptor, grep the path for every place that
constructs a fresh array instead of passing the existing one through.** The tell
is `$new = ['a' => $old['a'], 'b' => $old['b'], …]` — a whitelist by
construction, with no error when the whitelist is short.

## The same shape, load-bearing in the other direction

`ToolLoop::buildFunctionInfos()` also rebuilds — `FunctionInfo` is built from
name, invoker, description and parameters only. There that is **correct and
must stay**: it is what keeps extra keys OUT of the LLM tool-calling payload,
which strict provider APIs reject. So do not "fix" every rebuild you find —
decide per step whether it is a filter (keep) or an omission (fix).

⚠️ A docblock warning describes the risk at ONE layer. `ToolRegistryFacade`'s
docblock warns descriptors "are handed to the LLM … which strict provider APIs
reject outright", and `listTools()` really does return them verbatim — but the
consumer reconstructs, so the warning did not apply to my change. **Trace the
actual consumer before believing a comment about it.**

See [[an-undeclared-field-is-invisible]] (why the omission had no
symptom) and [[a-stub-never-fires-when-the-real-class-is-cloned]]
(why the same change was merge-ORDER dependent across repos).
