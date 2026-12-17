---
name: or-toolwhitelist-function-vs-tool-id
description: "OR's ToolRegistryFacade::listTools matched toolWhitelist per TOOL not per FUNCTION — silent zero-grant AND silent over-grant; plus hermiq's empty-resolved-ids = ALL TOOLS escalation"
metadata:
  node_type: memory
  type: reference
  originSessionId: 78f43279-c7e3-4c1f-986c-92330e3f6ec2
  hub: or-gotchas
  visibility: public
---

Three defects on the agent tool-grant path, all found 07-16 while closing the [[hermiq-llm-runner-exapp-deploy]] link-3 gaps. Same family as [[orphaned-capability-defect-class]]: every layer green, capability dead.

## 🔥 1. TWO ID SPACES: `listTools()` filtered per TOOL, `invokeTool()` resolves per FUNCTION (openregister#464)
`ToolRegistryFacade::listTools()` did `array_intersect(array_keys($toolRegistry->getAllTools()), $toolWhitelist)` — **registry ids** (`openregister.schema`, `openbuild.upsertSchema`). But consumers store **function ids** and `invokeTool()` always matched `name`-or-`mcpId`. Disagreed BOTH ways:
- **silent under-grant**: `list_schemas` (a real function; **30 of 74** built-in descriptors carry NO `mcpId`, so their only id is the bare `name`) matched nothing ⇒ **0 tools**, identical to a tool-less agent.
- **silent over-grant**: `openregister.schema` = ONE tool, FIVE functions ⇒ granting it hands over `delete_schema` too.
🔑 The **tool-catalog UI** (`/api/agents/{id}/tool-catalog`) emits `mcpId ?? name`, so it OFFERS `list_schemas` — an id that could never resolve. Fix: filter per function accepting name | mcpId | owning registry id.
⚠️ `openregister.schemas` (PLURAL) is NOT a real id — the tool is `openregister.schema`. The earlier "unexplained partial resolution" was just this typo failing silently.

## 🔥🔥 2. hermiq: empty resolved ids ⇒ **ALL TOOLS** (privilege escalation)
`ToolLoop::resolveFunctions()` ended `return $facade->listTools(toolWhitelist: $resolvedIds)`. **An empty whitelist means "all tools allowed"** there — so a grant set expanding to zero (e.g. wildcard `openregister.schema.*`, whose derived verb ids the catalog doesn't carry) silently granted the **ENTIRE catalog**, destructive tools included. Guard `if ($resolvedIds === []) return [];` before any facade re-query.

## 🔥 3. Fail-loud: "grants that match nothing" ≠ "no tools on purpose"
Both produce an empty function list ⇒ text-only run, all layers report success. Fixed by making `__none__` first-class (`ToolGrantResolver::NO_TOOLS_SENTINEL` + `isExplicitNoTools()`/`resolvesToNothing()`) and throwing `ToolGrantResolutionException` in `listAgentFunctions()`.
- ⚠️ `expandLegacyIds()` appends `openregister.{id}` to any dot-less id → it would turn `__none__` into `openregister.__none__` and make VALID tool-less agents throw. Exempt the sentinel.
- 🔑 `PUT /api/agents/{id}/tool-grants` body key is **`grants`**, NOT `tools` (wrong key ⇒ 400 "grants must be an array of strings"). It does **NOT** validate ids against the catalog — a bogus grant saves 200, which is how silent-zero agents happen.

## 🔥 4. The grant editor was READ-ONLY FOR EVERYONE (hermiq#120)
`AgentToolGovernanceWidget.isOwner()` read `agent.owner`, but the store returns an **OpenRegister object**: its own props are the schema fields; **owner is metadata under `@self`**. So `undefined === uid` for every user ⇒ `canEdit` always false ⇒ the tool-grant editor shipped permanently read-only, including for its owner. Live: `agent['@self'].owner === 'admin'` while `agent.owner` is absent. **Any store-fetched object: owner/organisation/created live in `@self`, never top level.**

## 🔑 i18n seam for an exception a USER reads
Translate at the **controller**, not in the exception: the exception carries structured data (`getGrants()`), and a service has no business knowing the reader's locale. hermiq's `l10n/*.json` are **hand-maintained** (no transifex, no `.js` twins — PHP `IL10N` reads the `.json`). ⚠️ If you concatenate the format string to satisfy the 150-char phpcs limit, the assembled runtime string must stay **byte-identical** to the catalogue key or every locale silently falls back to English — verify by extracting the literal from the source and comparing, and beware that a double-quoted PHP verification snippet will interpolate `%1$s` and give you a FALSE mismatch.

## 🔑 ChatStreamController masks ALL exception messages
`PUBLIC_ERROR_MESSAGE = 'An internal error occurred.'` — deliberate (messages can carry connection strings/key fragments). A fail-loud that only reaches the LOG is mute to the person who can fix it. Catch the safe-by-construction type explicitly and emit its message under its own code; leave the rest masked.

## 🔑 Where a brokered credential actually lives (cost 20 min of wrong-table hunting)
**Master data = OpenRegister**, custody = Doriath ([[credential-appside-injection]]). A "credential is gone" conclusion from `oc_doriath_secrets` is WRONG — that table stores the SECRET, keyed by a row whose `name` IS the credential UUID (`owner_type='application'`).
The credential OBJECT is `CredentialBrokerService::REGISTER='credential-broker'` / `SCHEMA='brokeredcredential'` → register **2437**, schema **4354** → magic table **`oc_openregister_table_2437_4354`** (columns are `_uuid`, `_deleted`, `name`, `provider`, `owner`, `allowed_apps` — note the `_` prefix on metadata, and it is NOT in `oc_openregister_objects`).
🔥 **Deleting a credential leaves a DANGLING `llm.anthropicConfig.credentialId`** — hermiq kept pointing at the soft-deleted (`_deleted` set) "Claud Temp Key" while the live "Calude max cli" had a NEW uuid, so every turn failed "could not be found in the credential broker, so its scope cannot be verified". The settings UI does not repoint or warn. Check the id against the magic table before believing "the key is gone".

## Test/ops gotchas
- ⚠️ **Symlinking `vendor/` into a worktree makes composer's autoloader resolve `$baseDir` back to the MAIN checkout** — tests then run against UNMODIFIED code and your new test "passes"/"fails" for the wrong reason. `cp -a` the vendor dir instead.
- ⚠️ Verifying a deploy by hashing the file AFTER `cp` records the OLD file's hash when cp FAILED (permission denied) → trivially self-matching. Compare dst against **SOURCE**.
- ⚠️ Files in the bind-mounted checkouts are often `www-data`-owned → `cp` gets EACCES; use `docker cp` (writes as root through the mount).
- ⚠️ `nextcloud.log` is ~2.8GB and high-volume: `tail -n 800` can miss an event from 30s ago. Use `tail -n 3000` + filter on the timestamp prefix.
- ⚠️ phpcs.xml scopes `<file>lib</file>` — `tests/` is NOT linted by the gate; forcing a path shows hundreds of out-of-scope "named arguments" errors.
