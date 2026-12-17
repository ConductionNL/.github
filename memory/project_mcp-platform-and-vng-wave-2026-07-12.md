---
name: mcp-platform-and-vng-wave-2026-07-12
description: "ADR-063 MCP-as-platform-abstraction + VNG-via-openconnector: FULLY BUILT + MERGED 2026-07-13. What shipped, the McpProviderBridge hint-drop bug, and the remaining follow-ups"
metadata:
  node_type: memory
  type: project
  originSessionId: 2fc74a26-5249-4d3a-9514-8d6cf82d6f6f
  hub: hub_programmes
  visibility: public
---

**✅ SPEC'D + BUILT + MERGED** (2026-07-12/13). Follow-up to [[pipelinq-deep-research-build-2026-07-12]]. User-directed: MCP = fleet-wide abstraction (no per-app MCP code), VNG Dutch APIs as an openconnector mapping layer, klantbeeld→English.

## ADR-063 — MCP as platform abstraction (hydra #102, MERGED)
Schemas declare `x-openregister-mcp` (coarse CRUD `{app}.{schema}.{search|get|create|update|delete}`, opt-in default-OFF); `#[McpTool]` PHP attribute for non-CRUD service tools; **OpenRegister = single registry serving BOTH surfaces** (JSON-RPC `/api/mcp` + `ToolRegistryFacade` chat path — a previously unreconciled duality); **hand-written > derived precedence** ⇒ zero-downtime schema-by-schema migration; Hermiq = sole consumer; hints advisory, OR RBAC authoritative; every invocation hash-chain audited (EU AI Act art.12/14). Supersedes ADR-035 D1, keeps D4. ⚠️ ADR filename collisions exist at 037/041/049/050/051; CLAUDE.md ADR index stops at 047.

## Shipped PRs
| Repo | PR | What |
|---|---|---|
| hydra | **#102**, **#103** | ADR-063; canonical manifest-schema `mcp` lockstep |
| openregister | **#355** → **#360** → **#363** | chain 1/3 dialect + `McpAnnotationValidator` (hooks `SchemaMapper::cleanObject()`, ANNOTATION_VOCABULARY); 2/3 `SchemaDerivedToolProvider` (one instance per owning app preserves the `getAppId()` prefix invariant; bounded search 20/100 + projection; audit `mcp.{verb}` + 3 nullable AuditTrail cols + migration); 3/3 `#[McpTool]` + `AttributeToolScanner` + `IMcpScannableServices` opt-in |
| nextcloud-vue | **#192** (beta) | advisory `mcp` manifest block + `TManifestMcp` typing (schema↔types sync guard would otherwise fail) |
| hermiq | **#50**, **#51** | grant grammar (`{app}.{schema}.*` read-only, `:write`, default-deny), `hermiq.searchTools` disclosure meta-tool, art.12/14 oversight surface, tool-approval gate |
| openconnector | **#134** | VNG generic gateway features (filter/expand translation, composite `maak-klantcontact` fan-out, self-URL/HAL, PUT/PATCH, referentienummer) + packaged ADR-015 config; **BSN hash-only policy** (2 rules incl. outbound guard) |
| pipelinq | **#389** leaf, **#390** dialect, **#386** rename | `register.d/82-vng-klantinteracties.json` + `vngActor` bridge; `x-openregister-mcp` on client/lead/ticket (read verbs; writes stay curated); Klantbeeld*→Customer360*, `/api/customer-360/summary` |

## 🔥 Load-bearing gotchas discovered
- 🔒 **SECURITY (fixed hermiq#57): curated 2-segment MCP write tools FAILED OPEN.** `ToolGrantResolver::isWriteOrDestructive()` returned `false` unconditionally for ANY id that wasn't a 3-segment `{app}.{schema}.{verb}` — so `pipelinq.createLead`/`logContactmoment` were never stripped by default-deny (empty `Agent.tools` = all tools ⇒ granted) and never tripped the approval gate (`requiresApprovalGate()` short-circuited BEFORE checking grant status). **Curated service tools are exactly where the dangerous ops live.** Now fails CLOSED. Precedence: descriptor `scope` > `destructiveHint` > `readOnlyHint` > verb-suffix fallback > fail-closed. **Lesson: a classifier that returns `false` for "I don't recognise this" is a fail-open default — an unrecognised input must be the MOST restrictive branch, not the least.**
- ⚠️ **Key-whitelisting is a recurring bug class here** — hint fields were silently swallowed at THREE separate sites (`McpProviderBridge::getFunctions()`, `SchemaDerivedToolProvider::buildDescriptor()` never emitting `scope`, `AttributeToolProvider::getTools()`). Any hop that rebuilds a descriptor from a fixed key list will drop new fields SILENTLY. When adding a descriptor field, grep every rebuild site; prove it end-to-end with a dual-surface test (JSON-RPC **and** facade), never trust "it's a pass-through".
- ✅ **Hints/scope were dropped in TWO places** (fixed or#373, closes or#369): `McpProviderBridge::getFunctions()` hardcoded 4 keys (name/mcpId/description/parameters) so hints never reached ANY facade consumer; AND `SchemaDerivedToolProvider::buildDescriptor()` validated per-verb `scope` at save time but **never emitted it** — so scope was missing on BOTH surfaces (the bridge can't drop what was never produced; my original issue text was wrong about this). `McpToolsService` + `ToolRegistryFacade` are transparent pass-throughs — those two were the only drop points. Hermiq had shipped a workaround (classify destructive from the 3-segment verb suffix).
- **ToolRegistry/listener id regex had to widen to 3 segments** (`^[a-z0-9_]+(\.[a-zA-Z0-9_]+)+$`) — without it every derived `{app}.{schema}.{verb}` tool was silently dropped from the chat surface. Recorded as MODIFIED REQ-002.
- **Invocation audit records the ambient NC session user, not the agent principal** — the `IMcpToolProvider` ABI carries no agent identity. Hermiq's oversight *correlates* via agent owner. Tighten when the ABI next evolves.
- **openspec change-delta parser reads only the requirement's FIRST line** for the MUST check — keep MUST on line 1.

## Follow-ups — both DONE 07-13
- ✅ **plq #393** `plq-mcp-provider-surgery` — `PipelinqToolProvider` **DELETED ENTIRELY** (its 8 CRUD tools are now derived; hand-written>derived precedence meant leaving them would permanently SHADOW the derived surface — a live trap for every other leaf that migrates). The 3 curated tools became `#[McpTool]` on **real services** (LeadService/TicketService) via a `PipelinqScannableServices` opt-in — business logic must not live in an MCP provider. Closes plq#381 (the winProbability alias died with `decorateLead()`; the declarative calc now stands unshadowed). 1579 tests 0 fail.
- ✅ **or #373** bridge hints + scope emission (above). Closes or#369.
- ✅ **or #377** `#[McpTool]` gains optional `readOnlyHint`/`destructiveHint`/`idempotentHint`/`scope` (reusing `McpAnnotationValidator::HINT_KEYS`/`SCOPES`, no parallel vocabulary). Closes or#374. → ✅ **plq #395** the 3 curated tools declare them (each verified against the method body: createLead/logContactmoment always create, no upsert ⇒ `scope: create`; pipelineForecast pure read). ⚠️ pipelinq ships a **CI-only stub** of the attribute (`tests/Stubs/Mcp/Attribute/McpTool.php`) — it must mirror the real signature or `ReflectionAttribute::newInstance()` throws in standalone tests. → ✅ **hermiq #57** consumes them (the fail-open fix above).
- ⏳ openconnector: internetaken/actoren/onderwerpobjecten endpoints not yet packaged (config-only now the leaf schemas exist).
- ⏳ **hermiq #58**: repo-wide `@spec` tags point at ARCHIVED change dirs (broken links) — canonical `openspec/specs/` is the only stable target; change paths evaporate on archive.

## Process notes
Codeberg 504s in bursts → retry loop w/ 45s backoff; **PR create can succeed despite an empty/504 response — always list-check before retrying**. nc-vue branches from **beta**. ⚠️ A parallel session landed `sourceType=webhook` on hermiq's Approval schema while I added `sourceType=tool` → **file-level union merge silently drops methods/constants**: after any wholesale "take theirs + re-insert mine", DIFF THE METHOD/CONSTANT LISTS both ways (`comm` on `grep -oP '(?<=function )\w+'`) before trusting it — cost 2 rounds of red tests. Watch `git add -A` after a conflict fix: it staged a stray `composer.phar` (fixed in #51).
