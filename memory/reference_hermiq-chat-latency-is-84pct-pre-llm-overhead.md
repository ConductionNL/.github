---
name: hermiq-chat-latency-is-84pct-pre-llm-overhead
description: "Measured 2026-07-29 — a hermiq chat turn took 59.2s of which the Claude CLI was only 8.0s; 49.5s is hermiq/OR work BEFORE the LLM is called. Plus two cli-mode bugs (stale broker cache, agent model passed to `claude --model`)."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-29T15:39:03.012Z
  hub: hub_platform
  visibility: public
---

2026-07-29, hermiq `executionMode: cli` with a real Claude Max credential ("Claude CLI", `provider: anthropic-cli`, `scope: personal`, `allowedApps:["hermiq"]`).

## 🔑🔥 The headline: the LLM is NOT the bottleneck

Split via `docker logs -t hermiq-llm-runner` against browser-side timestamps on one `POST /apps/hermiq/api/chat/send`:

| Phase | Time |
|---|---|
| Request start → runner receives `/run` | **49.5 s** (hermiq/OR pre-LLM work) |
| `claude` CLI executes (the actual LLM) | **8.0 s** |
| Runner returns → response to browser | 1.8 s |
| **Total** | **59.2 s** |

**84% of a chat turn is spent before the LLM is called.** Chasing model/provider speed cannot fix this. Reply was one word ("OK").

**What burns the 49.5 s** — `nextcloud.log` for the window shows, per single turn:
- **300 ×** `OCA\OpenConnector\Notification\ApprovalNotifier::prepare() threw InvalidArgumentException`
- **24 ×** `[MagicMapper] Failed to count in register+schema table` (SQLSTATE 42703 undefined column)
- **1 ×** `[MagicMapper] Cross-schema property superset exceeds the column budget; using metadata-only` — the cross-schema fan-out over **2,728** `oc_openregister_table_*` tables (same root as [[or-object-create-schema-fanout-and-union-planning]])
- 22 × `[MetricsService] Failed to record metric` + 22 × openconnector `eventId` type-validation failures

🔑 Measure the split before optimising anything: mark `docker logs -t <runner> | wc -l`, fire one turn, diff. The runner's own `info: /run` line is the LLM start boundary.

## ✅ FIXED 2026-07-29 — 91.4s → ~10s (commits a9916439, 1355eb4d, 69f7a994)

**Root cause was one orphaned TODO.** `ContextRetrievalHandler` computed
`$viewFilters` and never passed them, so `searchObjectsPaginated()` ran with
`_register`/`_schema` both null = every register on the instance.
`ObjectService::searchObjectsPaginated()` already accepts a `$views` param and
applies it via `applyViewsToQuery()` — the wiring really was one parameter, as
the TODO claimed. Retrieval is now gated: no resolved views = no retrieval.
⚠️ All 18 agents had EMPTY `views`, so the gate is what actually fixed it; the
wiring alone would have been a no-op. The fan-out was also making answers
*worse* (metadata-only stubs `{"id":"…"}` at similarity 1 stuffed the prompt).

🔑 **Keep the explicit `_register`/`_schema` nulls** — they block *ambient*
scope leaking in from a previous caller on the shared ObjectService. Declaring
scope on purpose and blocking ambient scope are different concerns.

## 🔑🔥 0.5s pre-LLM is BELOW the instance floor — don't promise it

Measured on this instance: a **trivial** hermiq endpoint (`/api/chat/health`,
does nothing) costs **319-459ms**. So ~0.4s is gone before any work happens,
and a turn additionally does OR object writes on the critical path
(conversation + user message BEFORE the LLM, assistant message after) at
~0.3-1.3s each. Realistic pre-LLM floor ≈ **1.4-3.0s**, not 0.5s. The only
remaining lever is moving those writes off the critical path — a durability
trade, not a tuning knob. See [[or-object-create-schema-fanout-and-union-planning]].

⚠️ Per turn the log shows **8 `object_created` + 2 `object_updated`** metrics
though hermiq itself writes only 3 objects (1 conversation + 2 messages,
confirmed 24 messages / 12 turns) — the rest are cascading handlers, each
firing a failing openconnector `eventId` type validation and a failing OR
MetricsService write.

## 🔑🔥 Bug 3 — hermiq's MCP tool catalogue was EMPTY (green-but-dead)

`HermiqToolProvider extends OCA\OpenRegister\Mcp\AbstractToolHandler`, a class
OR **removed** (its `Mcp/` now ships `IMcpToolProvider` + `BuiltIn/`). A missing
parent fails at **autoload, not compile**, so nothing errored at deploy — DI
just logged `[Application] Resolve failed … AbstractToolHandler not found` every
request and hermiq contributed **zero tools**. Surfaced as scheduled runs dying
with *"This agent's tool grants resolve to no tools: hermiq.listFiles"*.
The inheritance was vestigial (no `parent::` anywhere); dropping it fixed it.
🔑 A cross-app base class that disappears degrades to an empty catalogue, not a
fatal — check the parent still exists on the other side.

## 🔑 Cron on the subscription already works — impersonation was never missing

`ScheduleService` already does impersonate → dispatch → restore as the schedule
**owner** (`lastRunAsUser`), which is what `TalkTurnService` mirrors. Since the
broker's Guard 1 is a per-object owner check, a schedule owned by the credential
owner resolves the personal-scope Claude credential fine. Scheduled runs were
blocked by the dead MCP catalogue above, NOT by session/identity. Verified:
schedule went `status:"error"` → `status:"ok", error:null` on `claude-opus-4-8`.

## 🔑 Bug 1 — stale broker cache makes a valid credential "not found"

First turn failed 503: *"cannot use this credential: it could not be found in the credential broker, so its scope cannot be verified."* The credential was present and correct in `oc_openregister_table_2437_4354` (register `credential-broker` / schema `brokeredcredential`) and hermiq's `anthropicConfig.credentialId` already matched it.

`CredentialScopeResolver::scopeOf()` **can never return null** (defaults to personal), so a null from `scopeOfCredential()` means the candidate loop never matched — i.e. the PHP-side `findAll()` returned a list from *before* the credential existed. **`docker exec nextcloud apachectl graceful` cleared it** and the scope check passed. ⚠️ The error message conflates "not found" with "scope unreadable" — don't trust it to mean the credential is missing.

## 🔑 Bug 2 — governed turns pass the AGENT's model to `claude --model`

```
info: /run provider=anthropic model=qwen3.5-optimized:latest governed=yes
argv: claude ["-p","--model","qwen3.5-optimized:latest",…]  → exit=1
```
An agent whose `model` is an Ollama tag is handed verbatim to the `claude` CLI on the governed path, which exits 1 → *"the runner returned an error while executing the turn."* Ungoverned calls in the same request used `claude-opus-4-8` and returned `exit=0`. **Workaround: the agent's own `model` must be an Anthropic id** (a "Claude Test Agent" on `claude-opus-4-8` returns `PONG`, HTTP 200).

Latent: the generated `mcp.json` points at `http://localhost:8080/...`, which inside the runner container is the runner, not Nextcloud (the egress jail allows `80 -> nextcloud`).

## ⚠️ Not the cause this time — verify before blaming it

The egress jail was **clean**: from inside the runner, `api.anthropic.com` resolved to `160.79.104.10`, matching the boot-time iptables allow rule, `dns=3ms connect=20ms tls=55ms total=359ms`. So [[iptables-allowlist-dns-rotation-silent-drop]] did *not* apply — measure it rather than assuming.

Related: [[hermiq-llm-runner-exapp-deploy]] (the runner container had simply exited; `docker start hermiq-llm-runner`).
