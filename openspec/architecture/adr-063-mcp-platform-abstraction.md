# ADR-063: MCP is a platform abstraction — schema-declared tools, OR-derived, Hermiq-consumed

## Status
Proposed (2026-07-12)

## Date
2026-07-12

## Context

[ADR-034](adr-034-ai-chat-companion.md) established `OCA\OpenRegister\Mcp\IMcpToolProvider` — the opt-in PHP interface an app implements to expose tools to the AI — and [ADR-035](adr-035-mcp-per-app-coverage.md) turned implementing it into a fleet-level *expectation*: "every app with a user-actionable surface ships a provider class, or records why not." Both ADRs treat MCP tools as **app-authored code**: each app hand-writes a `{App}ToolProvider` with a `listTools()` catalog and an `invokeTool()` dispatcher.

Eighteen months of fleet work show that this is the wrong default. The verified current state (read at HEAD 2026-07-12):

- **Per-app providers are mostly re-typed CRUD.** pipelinq's `PipelinqToolProvider` hard-codes 11 tools as `TOOL_DESCRIPTORS` plus an `if/else` dispatch; of those, 8 are plain OpenRegister search/get/create/update/delete on the client / lead / ticket schemas — the AI could already do all of it through OR's generic object surface. Only `createLead`, `logContactmoment`, and the `pipelineForecast` aggregation carry app-specific behaviour. decidesk's pilot provider (~14 tools), procest (~3), and hermiq's own NC-native provider (6+) show the same ratio: the majority is boilerplate that duplicates OR abstractions ([ADR-022](adr-022-apps-consume-or-abstractions.md)) and re-encodes as opaque service code the exact behaviour [ADR-031](adr-031-schema-declarative-business-logic.md) says to declare in the schema register. openconnector ships no provider at all.

- **There are two unreconciled serving surfaces.** Every tool must be reachable from both:
  - the **JSON-RPC MCP server** — `lib/Controller/McpServerController.php` (`POST /api/mcp`) + `lib/Service/Mcp/{McpProtocolService,McpToolsService,McpResourcesService}.php`, first-wins on tool-name collision; and
  - the **chat/agent path** — `lib/Service/ToolRegistry.php` (lazy `ToolRegistrationEvent`, id regex `^[a-z0-9_]+\.[a-zA-Z0-9_]+$`) + `lib/Tool/McpProviderBridge.php` (dotted id + `_`-alias) fronted by the public cross-app facade `lib/Service/Mcp/ToolRegistryFacade.php` (`listTools(array $toolWhitelist = [])`, `invokeTool(string $toolId, array $arguments)`), sanctioned by gate-27 / [ADR-041](adr-041-cross-app-commands-via-events.md) as the one blessed inbound surface (the facade change `or-tool-registry-facade` is still in-flight).

  Nothing today *names* this duality or guarantees a new tool feeds both. A provider added for the chat path is invisible to `/api/mcp` unless the author remembers to wire both. This is a latent divergence bug the fleet has not yet paid for only because so few tools exist.

- **`x-openregister-mcp` has a proven precedent shape but does not exist.** OR already folds `x-openregister-{lifecycle,calculations,aggregations,notifications,relations,widgets}` — top-level keys per schema in `components.schemas.<Schema>` — into the schema's `configuration` on import (ADR-031). ADR-031's own benefits table *already lists* "MCP exposure / discovery" as a declarative payoff of the aggregation and lifecycle engines. The dialect that would make that payoff real was never specified.

- **Governance is now a deadline, not an aspiration.** Hermiq's wedge is *governed* scheduled agents; the EU AI Act transparency and human-oversight obligations (art. 12 record-keeping, art. 14 human oversight) bind from **2026-08-02**. An agent that calls tools with no per-invocation audit trail, no scoped non-human identity, and no enforced allowlist cannot demonstrate *doelbinding*. The tool layer is where that evidence is produced, and it is currently produced nowhere.

- **Web research (Specter research 2026-07-12; 35 sources, 15 insights) is unambiguous on granularity.** Naïvely projecting every REST endpoint to an MCP tool degrades LLM tool-selection accuracy by ~9.5% and burns 30k+ tokens of context before the first useful call (Speakeasy 50-server study; arXiv 2508.12566). The durable pattern is a **small, coarse, verb-shaped** tool set per resource — `search` (filters + pagination + field projection), `get`, `create`, `update`, `delete` — reusing the resource schema as `inputSchema` / `outputSchema` (`structuredContent`, MCP spec 2025-06-18). Anthropic's Tool Search / deferred-loading and code-execution modes cut tool-catalog token cost 85–98.7% — a consumer-side concern, not a per-app one.

The conclusion those facts force: **MCP is not a per-app feature to be authored; it is a platform abstraction to be derived.** Apps should *declare* which schemas are AI-reachable and with what posture, exactly as they declare lifecycle and notifications today; OpenRegister should *derive* the coarse CRUD tools from that declaration and serve them through both surfaces from one registry; the rare non-CRUD behaviour that genuinely needs code should be *annotated*, not hand-registered; and Hermiq should be the *sole consumer* that governs invocation. This ADR supersedes ADR-035's "every app ships a provider class" with "every schema declares `x-openregister-mcp` (or the app records an opt-out)," and reconciles the two-surface duality by naming a single derivation point that feeds both.

## Decision

### 1. Schema-declared CRUD tools via a new `x-openregister-mcp` dialect

A schema opts into MCP by declaring a top-level `x-openregister-mcp` key in its `components.schemas.<Schema>` block in `lib/Settings/{app}_register.json`, alongside the existing `x-openregister-*` family. OpenRegister folds it into the schema's `configuration` on import (identical mechanism to `x-openregister-notifications`, ADR-031).

For each opted-in schema, OR derives a **fixed, coarse CRUD tool template** — one tool per enabled verb, never one per REST endpoint:

| Verb | Shape |
|---|---|
| `search` | filters + pagination + field projection; the schema is the item shape of the result set |
| `get` | one object by id; the schema is the `outputSchema` |
| `create` | the schema (writable subset) is the `inputSchema`; returns the created object |
| `update` | id + writable subset; returns the updated object |
| `delete` | id; returns a deletion receipt |

Tools reuse the schema itself as `inputSchema` / `outputSchema` and return `structuredContent` per MCP 2025-06-18. This coarse-per-resource template is a deliberate rejection of endpoint-level tool explosion (Context, Specter research 2026-07-12).

### 2. Annotation-declared service tools via a net-new `#[McpTool]` attribute

Behaviour that is genuinely *not* CRUD — pipelinq's `createLead` (side-effecting composite create), `logContactmoment`, the `pipelineForecast` aggregation — is declared with a net-new PHP attribute `#[McpTool]` on the service method (php-mcp/server pattern; tool schema inferred from parameter type hints + docblocks). OpenRegister's discovery scans installed apps' attributed service methods by runtime reflection and registers them in the **same catalog** as the derived CRUD tools. The annotated method invokes the app's **own** services in-process; there is no cross-app RPC (ADR-041 / gate-27 preserved). This reflection scanner is net-new — no attribute scanning exists fleet-wide today.

An annotated tool is the *exception path*: reach for it only when no `x-openregister-mcp` verb expresses the behaviour, exactly as ADR-031's "PHP guard" is the exception to declarative lifecycle. A hand-written descriptor for something a CRUD verb already covers is a review finding.

### 3. OpenRegister is the single registry + server; it feeds BOTH surfaces from one derivation

The `IMcpToolProvider` ABI (`getAppId()`, `getTools()`, `invokeTool()`; ids MUST start `{appId}.`; runs in the caller's NC session; provider owns the IDOR check) is **kept unchanged**. Derived CRUD tools and annotated service tools are served *through* it: OR ships a built-in `SchemaDerivedToolProvider` (one instance covering every opted-in schema across every installed app) and folds the `#[McpTool]` scan results into the same catalog.

The derivation feeds **both** serving surfaces from one point:
- the JSON-RPC MCP server (`McpToolsService` / `POST /api/mcp`), and
- the chat/agent facade (`ToolRegistryFacade` → `McpProviderBridge` → `ToolRegistry`).

This is the reconciliation of the two-registry duality named in Context: there is **one catalog, two read surfaces**, never two catalogs. A tool that exists is, by construction, reachable from both. Any future serving surface subscribes to the same catalog rather than maintaining its own.

**Precedence is explicit: hand-written > derived.** When a hand-written provider tool and a derived tool collide on id, the hand-written tool wins (this makes the existing "first-wins" behaviour a deliberate rule, not an accident of registration order). This lets an app migrate schema-by-schema: it declares `x-openregister-mcp` on a schema, and the derived tools appear *only for the ids its provider does not already own*, so nothing breaks mid-migration. When the app deletes the now-redundant hand-written CRUD tool, the derived tool takes over the id transparently.

### 4. Hermiq is the sole consumer, via `ToolRegistryFacade`

Hermiq's engine (`lib/Service/Engine/ToolLoop.php`) remains the **only** agent consumer/orchestrator (ADR-034 amendment 2026-07-05, unchanged). It reads the active `Agent.tools` whitelist, calls `ToolRegistryFacade::listTools(whitelist)`, and dispatches via `FacadeToolInvoker.__call → invokeTool()` — in-process PHP, no HTTP. Hermiq keeps its own `HermiqToolProvider` for NC-native tools that have no OR schema. No other app consumes the registry to drive an agent loop; the facade is the single blessed inbound surface (gate-27 / ADR-041).

### 5. Namespacing: `{appId}.{schema}.{verb}` for derived tools

Derived CRUD tool ids are `{appId}.{schema}.{verb}` — e.g. `pipelinq.lead.search`, `pipelinq.lead.create`. Annotated service tools keep the ADR-034 `{appId}.{toolName}` shape (e.g. `pipelinq.createLead`). Both satisfy the existing `{appId}.`-prefix rule `McpToolsService` mechanically enforces; the three-part form for derived tools makes the (app, resource, action) triple legible to the LLM and collision-free across schemas. The chat-path id regex (`^[a-z0-9_]+\.[a-zA-Z0-9_]+$`) is widened to admit the two-dot form.

### 6. Opt-in, default-OFF, per-agent whitelists

`x-openregister-mcp` is **absent by default** — a schema exposes no tools until it declares the dialect with `"enabled": true`. This is the inverse of ADR-035 Decision 1's "provider is the default expectation": the *declaration* is the deliberate, recorded act, and its absence means "not AI-reachable," not "an omission to be soft-flagged." Curation then narrows further at the agent boundary: the per-agent `Agent.tools` whitelist (ADR-035 Decision 4, kept) filters the derived catalog per agent at list time. Empty whitelist means "all discovered tools." Progressive disclosure over large catalogs (deferred tool loading / tool-search meta-tool, ~85% token cut; code-execution mode, 98.7%) is a **Hermiq-side** consumer feature, not a per-app concern (Specter research 2026-07-12).

### 7. Hints are untrusted UX; OR RBAC is authoritative

Each derived or annotated tool carries MCP tool annotations — `readOnlyHint`, `destructiveHint`, `idempotentHint` (tools spec 2025-11-25) — derived from the verb (`search`/`get` → `readOnlyHint: true`; `delete` → `destructiveHint: true`) or declared per-tool in the dialect. **These hints are advisory UX only.** They MAY drive a confirmation prompt or an icon; they MUST NOT be the authorization gate. The authoritative gate on every `invokeTool()` is OpenRegister RBAC evaluated in the caller's session (ADR-034 Decision 7; [ADR-005](adr-005-security.md) Rule 3 / IDOR). A tool annotated `readOnlyHint: true` that the RBAC layer would deny is still denied; a missing or lying hint never widens access.

### 8. Every invocation is audited (EU AI Act art. 12 / 14)

`SchemaDerivedToolProvider` (and the annotated-tool path) writes an **invocation audit record** on every `invokeTool()`: agent identity (the registered non-human identity of the calling agent), tool id, parameters, a result summary, and the register/schema/objects touched. Agents are registered non-human identities with scoped keys; the per-agent allowlist (Decision 6) is enforced at invoke time as the machine-checkable expression of *doelbinding*. This log is the substrate Hermiq's oversight surface (art. 14 human oversight) consumes; it is what lets a deployment demonstrate art. 12 record-keeping before the 2026-08-02 obligation. The audit record reuses OR's existing object-audit infrastructure (ADR-022) rather than a bespoke log.

### The `x-openregister-mcp` dialect (canonical)

Declared as a top-level key on a schema object in `lib/Settings/{app}_register.json` (`components.schemas.<Schema>`); OpenRegister folds it into the schema's `configuration` on import. Shape modelled on `x-speakeasy-mcp` (Specter research 2026-07-12):

```jsonc
"x-openregister-mcp": {
  "enabled": true,                          // default false — absence = not AI-reachable
  "tools": {
    "search": {
      "description": "Find leads by stage, owner, or free-text over name and company.",
      "filters": ["stage", "ownerId", "createdAfter"],   // whitelisted query fields
      "projection": ["id", "name", "company", "stage", "ownerId"],
      "scope": "read",                       // maps to OR RBAC action; authoritative gate
      "readOnlyHint": true                   // advisory only (Decision 7)
    },
    "get": {
      "description": "Fetch one lead by id, with full detail.",
      "scope": "read",
      "readOnlyHint": true
    },
    "create": {
      "description": "Create a new lead.",
      "scope": "create",
      "destructiveHint": false,
      "idempotentHint": false
    },
    "update": {
      "description": "Update mutable fields on a lead.",
      "scope": "update",
      "destructiveHint": false,
      "idempotentHint": true
    },
    "delete": {
      "enabled": false                       // per-verb opt-out; this schema exposes no delete tool
    }
  }
}
```

- **enabled** (schema level, default `false`): the schema exposes no MCP tools until set `true`. A per-verb `"enabled": false` under `tools.<verb>` suppresses that one verb (e.g. an append-only schema exposes no `delete`).
- **tools.<verb>**: one of `search` | `get` | `create` | `update` | `delete`. Omitting a verb key means OR derives it with defaults; declaring it lets the author override `description`, `filters`, `projection`, `scope`, and hints. No other verbs are valid — coarse-per-resource is the whole contract (Decision 1).
- **filters** (search only): the whitelist of schema properties that may appear as query filters. Absent → OR derives a conservative default from indexed/scalar properties.
- **projection** (search only): the fields returned per item. Absent → a compact schema-derived default; the full object is always available via `get`.
- **scope**: the OR RBAC action the tool maps to (`read` | `create` | `update` | `delete`). This is the **authoritative** authorization gate; the `*Hint` fields are advisory (Decision 7).
- **readOnlyHint / destructiveHint / idempotentHint** (optional): MCP tool annotations (2025-11-25). Derived from the verb when omitted; never widen access.

Derived by OpenRegister's `SchemaDerivedToolProvider` and served through the kept `IMcpToolProvider` ABI onto both the JSON-RPC server and the chat facade. **Do NOT hand-write** a CRUD `IMcpToolProvider` for a schema that can declare the dialect — declare it. Reserve hand-written providers and `#[McpTool]` service annotations for genuinely non-CRUD behaviour (Decision 2). Worked consumer: `pipelinq/lib/Settings/pipelinq_register.json` (client / lead / ticket schemas), via the `pipelinq-mcp-provider-declarative-migration` change.

## Consequences

### Positive

- **Apps stop shipping MCP boilerplate.** pipelinq's 11-tool hand-rolled provider collapses to a dialect declaration on three schemas plus three `#[McpTool]` methods. decidesk, procest, openconnector, and every future app get their CRUD tools for free the moment they declare the dialect — the same "apps shrink" payoff ADR-031 delivered for lifecycle and notifications, now for the AI surface.
- **The two-surface duality is closed by construction.** One catalog, derived once, read by both the JSON-RPC server and the chat facade. A tool can no longer exist on one surface and not the other; there is nowhere for the two to diverge.
- **Declarative uniformity across the fleet.** `pipelinq.lead.search` and `decidesk.motion.search` behave identically — same filter/projection semantics, same RBAC gate, same audit shape, same hints — because they are derived from one template, not hand-written per app.
- **Governance becomes mechanical.** Every invocation is logged with agent identity and data touched; the per-agent allowlist is enforced at invoke time; agents are scoped non-human identities. This is exactly the art. 12 / 14 evidence Hermiq's wedge sells, produced automatically rather than per-app.
- **LLM accuracy and token budget improve.** Coarse verb-shaped tools (not per-endpoint) keep tool-selection accuracy high and the catalog small; progressive disclosure on the Hermiq side cuts catalog token cost further (Specter research 2026-07-12).
- **The ABI is untouched.** `IMcpToolProvider`, the `{appId}.` prefix rule, the session-scoped auth flowthrough, and Hermiq's facade consumption are all preserved. Existing hand-written providers keep working unchanged until their owners migrate.

### Negative

- **Two net-new OR capabilities before any app benefits.** The dialect + validators (`or-mcp-schema-dialect`), the `SchemaDerivedToolProvider` feeding both surfaces with explicit precedence + audit (`or-mcp-derived-tool-provider`), and the `#[McpTool]` reflection scanner (`or-mcp-tool-attribute`) must land in OpenRegister first. Mitigated by the ADR-032 chain sequencing (config → code → code) and by hand-written providers continuing to work meanwhile.
- **Reflection scanning is new fleet machinery.** No attribute scanning exists today; the `#[McpTool]` scanner adds a runtime-reflection discovery pass over installed apps' services. Mitigated by scoping it to the annotated-method exception path (most tools are derived, not annotated) and caching the scan.
- **Coarse tools can under-serve a niche query.** A schema whose real use needs a bespoke filtered projection the five verbs don't express must fall back to a `#[McpTool]` method. Acceptable: this is the same declarative-vs-imperative seam ADR-031 already draws, and the fallback is bounded and documented.
- **Hints could be mistaken for authorization.** An implementer might read `destructiveHint`/`readOnlyHint` as a gate. Decision 7 makes the rule explicit and RBAC authoritative; a reviewer finding covers any code that branches security on a hint.

### Migration

- **Chain (ADR-032), specs-only this wave — no implementation ships here.**
  - **openregister** — `or-mcp-schema-dialect` (`kind: config`: dialect JSON-schema + validators + docs) → `or-mcp-derived-tool-provider` (`kind: code`: `SchemaDerivedToolProvider` feeding both surfaces, explicit hand-written>derived precedence, invocation audit log) → `or-mcp-tool-attribute` (`kind: code`: `#[McpTool]` attribute + reflection scanner + registration).
  - **hermiq** — `agent-tool-governance-and-disclosure` (`kind: code`: progressive-disclosure / tool-search meta-tool, per-agent scoping UX over the derived catalog, art. 12/14 oversight surface consuming OR's invocation log).
  - **nextcloud-vue** — `manifest-v2-mcp-block` (`kind: config`: a top-level `mcp` block on the v2 manifest for page/agent-facing tool **visibility hints only** — the register stays the source of CRUD truth; reconcile the schema drift with the hydra copy, lockstep).
  - **pipelinq** — `mcp-provider-declarative-migration` (`kind: config`-leaning: declare `x-openregister-mcp` on client / lead / ticket; delete the derived-CRUD-equivalent hand-written tools; keep `createLead` / `logContactmoment` / `pipelineForecast` as `#[McpTool]` service annotations; resolves pipelinq #381's `winProbability` alias question by reading the declarative calculation).
- **The five existing per-app providers migrate schema-by-schema, never big-bang.** Explicit hand-written>derived precedence (Decision 3) is what makes this safe: an app declares the dialect on one schema, the derived tools fill only the ids its provider does not already own, then it deletes the redundant hand-written CRUD tool and the derived tool assumes the id transparently. decidesk (~14), pipelinq (11), procest (~3) migrate their CRUD tools to declarations and keep only their genuine service tools as `#[McpTool]`; hermiq keeps `HermiqToolProvider` for NC-native tools with no OR schema; openconnector (no provider today) declares the dialect on any schema it wants AI-reachable.
- **No live behaviour reverts.** The `IMcpToolProvider` ABI, the JSON-RPC server, and the facade are unchanged; a `git revert` on this ADR removes only the specs. Existing providers keep serving their tools throughout.

## Relationship to other ADRs

- **Supersedes [ADR-035](adr-035-mcp-per-app-coverage.md) Decision 1.** "Every app with a user-actionable surface ships an `IMcpToolProvider` class (or records an opt-out)" is replaced by "every schema that should be AI-reachable declares `x-openregister-mcp` (or the app records an opt-out)." The unit of coverage moves from *app → provider class* to *schema → dialect declaration*. See the amendment appended to ADR-035.
- **Reframes ADR-035 Decision 2.** The spec-time question "does this add an MCP-callable surface?" stays, but the answer is no longer "add a tool to the provider's `listTools()`/`invokeTool()`" — it is "add / extend an `x-openregister-mcp` declaration on the schema (or, for non-CRUD, a `#[McpTool]` method)." The proposal `### MCP coverage` section and its team-po / team-architect enforcement remain; only the shape of a valid answer changes.
- **Keeps ADR-035 Decision 4 intact.** Providers/derivation expose everything safe; the per-agent `Agent.tools` whitelist curates per agent. `{appId}.` namespacing is kept and extended to `{appId}.{schema}.{verb}` for derived tools (Decision 5).
- **Parents: [ADR-031](adr-031-schema-declarative-business-logic.md) and [ADR-022](adr-022-apps-consume-or-abstractions.md).** This ADR is the MCP member of the `x-openregister-*` declarative family ADR-031 defines — MCP exposure is already named as a declarative payoff in ADR-031's benefits table; this ADR gives it a dialect. ADR-022 names MCP discovery as an OR-owned abstraction; deriving tools in OR from schema declarations is that ownership made concrete.
- **Constrained by [ADR-034](adr-034-ai-chat-companion.md) and [ADR-041](adr-041-cross-app-commands-via-events.md).** ADR-034's `IMcpToolProvider` ABI, session-scoped auth flowthrough (Decision 7 here), and the 2026-07-05 "Hermiq is sole orchestrator" amendment are all preserved unchanged. ADR-041 / gate-27 keeps the `ToolRegistryFacade` as the one blessed inbound surface and forbids cross-app RPC — annotated `#[McpTool]` methods invoke the app's own services in-process, never a sibling app, so this ADR stays inside that boundary.

## Follow-up work

Tracked as work items from this ADR's source change; **not** part of this specs-only wave:

- **Hydra gates + team-* skill prompts** that reference the "every app ships a provider class" expectation must be re-pointed at the dialect declaration. Concretely: the ADR-035-derived reviewer soft-flag and the `team-po` / `team-architect` / `team-backend` MCP-coverage steps should look for an `x-openregister-mcp` declaration (or a recorded opt-out) rather than an `IMcpToolProvider` class; the ADR-031 builder declarative-first rule extends to "declare `x-openregister-mcp` before authoring a CRUD provider." A future mechanical gate (analogue of the deferred `hydra-gate-30-prefer-declarative`) could soft-flag a hand-written CRUD `IMcpToolProvider` on a schema that could declare the dialect — deferred until a false-positive baseline exists.
- **manifest-v2 schema lockstep (hydra ↔ nc-vue).** The v2 manifest (ADR-036) has no `mcp`/`capabilities`/`tools` key, and the hydra copy (`hydra/scripts/schemas/app-manifest-v2.schema.json`) and nc-vue copy (`nextcloud-vue/src/schemas/app-manifest-v2.schema.json`) have already drifted. The `manifest-v2-mcp-block` change must land the visibility-hint `mcp` block in **both** copies in lockstep — the register stays the source of CRUD truth; the manifest block carries page/agent-facing visibility hints only.
- **Transport future: streamable HTTP + OAuth 2.1.** The direction is a streamable-HTTP MCP transport with an OAuth 2.1 resource server (`.well-known` per RFC 9728) reusing Nextcloud identity, so external MCP clients can reach the same catalog under the same RBAC. Recorded as direction only; the full OAuth build is explicitly **not** specced now.

## Related

- **[adr-035-mcp-per-app-coverage.md](adr-035-mcp-per-app-coverage.md)** — superseded/refined by this ADR (Decision 1 superseded, Decision 2 reframed, Decision 4 kept); see its "Superseded/refined by ADR-063 (2026-07-12)" amendment.
- **[adr-034-ai-chat-companion.md](adr-034-ai-chat-companion.md)** — defines the `IMcpToolProvider` ABI, auth flowthrough, and (2026-07-05 amendment) Hermiq-as-sole-orchestrator, all preserved here.
- **[adr-031-schema-declarative-business-logic.md](adr-031-schema-declarative-business-logic.md)** — the `x-openregister-*` declarative family this ADR joins; MCP exposure is already in its benefits table.
- **[adr-022-apps-consume-or-abstractions.md](adr-022-apps-consume-or-abstractions.md)** — MCP discovery is an OR-owned abstraction; this ADR realises that ownership as schema-driven derivation.
- **[adr-041-cross-app-commands-via-events.md](adr-041-cross-app-commands-via-events.md)** — gate-27 keeps `ToolRegistryFacade` the one blessed inbound surface and forbids cross-app RPC; annotated tools stay in-process.
- **[adr-036-universal-widget-manifest.md](adr-036-universal-widget-manifest.md)** — the v2 manifest that gains the visibility-hint `mcp` block (follow-up, lockstep hydra ↔ nc-vue).
- **[adr-005-security.md](adr-005-security.md)** — Rule 3 (per-object IDOR) is the authoritative gate hints must never override (Decision 7).
- **Source change**: `hydra/openspec/changes/mcp-platform-abstraction/` — proposal, spec, design, tasks for this ADR.
- **Specter research 2026-07-12** — 35 sources / 15 insights on MCP tool granularity, `x-speakeasy-mcp` dialect shape, hint-vs-RBAC, progressive disclosure, and AI Act art. 12/14 governance; persisted to the Specter intelligence DB.

## Ownership

- **OpenRegister** owns the `x-openregister-mcp` dialect + validators, `SchemaDerivedToolProvider` (both-surface feed + hand-written>derived precedence + invocation audit log), and the `#[McpTool]` attribute + reflection scanner. The `IMcpToolProvider` ABI and both serving surfaces stay OR-owned.
- **Hermiq** owns the sole-consumer loop, per-agent scoping / progressive disclosure, and the art. 12/14 oversight surface consuming OR's invocation log.
- **`nextcloud-vue`** owns the v2-manifest `mcp` visibility-hint block, reconciled lockstep with the hydra schema copy.
- **Hydra** owns the gate + team-* skill prompt re-pointing (follow-up) and this ADR.
- **Each app's maintainers** own migrating their per-app provider to `x-openregister-mcp` declarations + `#[McpTool]` service annotations, schema-by-schema, on their own cadence.
