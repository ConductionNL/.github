# ADR-080: The Store Plane — OpenRegister owns discovery, the app owns install

## Status

Proposed

## Date

2026-08-03

## Context

Three unrelated ideas currently share the words "store", "catalog" and
"template" across the fleet, and only one of them has a working mechanism
behind it. A 2026-08-03 scan of all 21 manifest-shipping apps found:

| Surface | Apps | Icon | Registry-backed? |
|---|---|---|---|
| **Store** — browse a registry, install *into this instance* | openbuild (`application-template`), hermiq (`agenttemplate`), openconnector (labelled **"Catalog"**, `catalog_item`) | `StoreOutline` ×2, **`ViewGridOutline`** ×1 | openbuild only |
| **Templates** — reusable content blueprint used at runtime | docudesk, openregister, scholiq (×2) | `FileReplaceOutline` | n/a |
| **Catalogue** — an outward-facing *published* catalogue | opencatalogi ("Catalogs"/"Catalogue") | **`icon-files`** | n/a |

Two of these are already ADR-077 violations. openconnector's store renders with
`ViewGridOutline`, which the vocabulary assigns to the **`apps`** concept — so
one glyph means "Apps" in openbuild and "the store" in openconnector, exactly
the overloading ADR-077 rule 5 forbids. opencatalogi's `icon-files` is a legacy
Nextcloud CSS class and carries the NC34 invisible-glyph hazard ADR-077
Context (1) documents.

Neither is caught today, and the reason is instructive: **gate 60 validates
icon names, but cannot recover a concept from an arbitrary label.** ADR-077
says so explicitly — a label-count heuristic flags correct manifests, so the
gate deliberately does not try. "Catalog" is not a vocabulary concept slug, so
nothing connects it to `store`. The vocabulary already holds all three
concepts as a bijection (`store` → `StoreOutline` (Tier A), `template` →
`FileReplaceOutline`, `catalogue` → `Bookshelf`, `apps` → `ViewGridOutline`);
what is missing is the **naming discipline that makes the concept legible** to a
gate and to a user.

Underneath the naming problem is a capability problem. Only **openbuild** has a
real store: an admin-configured registry base URL + write-only read token +
register segment in `IAppConfig`, a server-side proxy
(`lib/Service/RemoteTemplateStoreService.php`, 331 lines) that is SSRF-guarded,
redirect-refusing, timeout-bounded and outcome-mapped, a thin controller
(`lib/Controller/StoreController.php`, 199 lines) that authenticates and
validates slugs, and a documented no-registry fallback to built-in templates.
hermiq's Store and openconnector's Catalog are local-only card grids — the same
word, none of the mechanism.

And openbuild's implementation openly reports that it lives in the wrong place:

```php
// Prefer OpenRegister's SSRF guard (a hard dependency at runtime). The
// dynamic class-string + call_user_func keeps static analysis happy when
// OR's source is not on the analyser path; a missing class falls through
// to the local scheme/host guard below (fail-closed).
$guard = '\\OCA\\OpenRegister\\Service\\SecurityService';
if (class_exists($guard) === true) {
    call_user_func([$guard, 'assertSafeFetchUrl'], $url);
```

A security-critical guard reached by dynamic class-string, with a weaker
fallback if the class is absent, is what "this code is in the wrong app" looks
like. The store protocol is *already* an OpenRegister protocol on both ends:
the registry is a remote OpenRegister instance exposing objects over
`/apps/openregister/api/objects/{register}/{schema}`. OpenRegister is the
server; it should also own the client. ADR-076 established the precedent —
scaffolding that every app needs is an AppHost consumable, not a template to
copy — and the AppHost layer already ships `GenericSettingsService`,
`GenericAdminSettings`, `GenericPreferencesController` and
`RegisterConfigResolver`.

## Decision

### 1. Three concepts, three words, never mixed

- **Store** — browse a registry and **install into this instance**. Label
  "Store", concept `store`, icon `StoreOutline` (Tier A).
- **Templates** — a reusable **content blueprint used at runtime** by the app.
  Concept `template`, icon `FileReplaceOutline`.
- **Catalogue** — an **outward-facing published catalogue** of records for
  other people to consume. Concept `catalogue`, icon `Bookshelf`.

"Catalog"/"Catalogue" as a name for a store surface is forbidden — it is the
name of a different concept, and it also collides with the OpenCatalogi product.
This ADR assigns no new glyphs; ADR-077 already did. What it adds is the naming
rule that makes the concept recoverable.

### 2. OpenRegister owns store discovery

OpenRegister's AppHost layer SHALL own the store client as
`lib/AppHost/Service/GenericStoreService.php`, lifted from openbuild's
implementation and parameterised by a per-app **store descriptor**:

- `appId` — the app whose `IAppConfig` holds the connection.
- `schema` — the remote schema slug (`application-template`, `catalog_item`,
  `agenttemplate`, …).
- `defaultRegister` — the remote register segment.
- `cardFields` — the map that normalises a remote object to a search card.

The generic service owns, once, for everybody: `isConfigured()`, `search()`,
`resolve()`, and the guarded `fetch()` — SSRF validation via
`SecurityService::assertSafeFetchUrl` **called directly** (no class-string, no
weaker fallback, because in OpenRegister the class is always there),
`allow_redirects: false`, bounded timeouts, Bearer-only token use, and the
four-outcome contract (`ok` / `not_configured` / `store_unreachable` /
`store_invalid_response`). The token is write-only from the UI: reads expose a
`registry_token_set` boolean and never the value; saving an empty token leaves
the stored token unchanged.

### 3. The app owns install, and only install

`install` does not generalise and SHALL NOT be pushed into AppHost. Cloning an
`application-template` into a virtual app, enabling a connector adapter, and
instantiating an agent template are genuinely different operations with
different authorization. Each app keeps its own install action, calling
`GenericStoreService::resolve()` for the payload.

> **Amended 2026-09-03. Install IS provided by AppHost, declaratively.**
> Ruben's decision, taken while ADR-114 Decision 4 was about to put a Store in
> fifteen more apps: *"lets abstract store to something that is provided by
> open register and doesnt have a backend per app"*.
>
> **What this decision actually rejected, and why that does not apply.** Every
> one of the three failures documented below is about a cross-app **base
> class**: `extends` is resolved by the autoloader rather than the container,
> so an absent OpenRegister 500s every route in the consuming app, leaf tests
> cannot load the subclass, and phpstan refuses *"extends unknown class"*. The
> replacement uses **no inheritance at all**. The leaf app aliases a route at a
> controller the engine owns, which is the same mechanism ADR-040 already uses
> for `/api/health` and `/api/metrics`, and which this ADR's own Decision 2
> already blessed as *"a service, consumed by composition"*.
>
> **The other half of this decision is answered by making the difference data.**
> The claim that install does not generalise was measured against one
> implementation, dossiq's, and it turned out that the operation was identical
> everywhere: refuse what the allowlist does not name, strip the remote
> identity so the write CREATES, save, report per component. The only thing
> that genuinely varied was **which schemas an install may write**, and that is
> a list, not code.
>
> So an adopting app declares a `store` block in its manifest and writes no PHP:
>
> ```json
> "store": {
>   "schema": "case-type-template",
>   "localRegister": "dossiq",
>   "installable": ["caseType", "workflowTemplate"],
>   "builtIn": [ … ]
> }
> ```
>
> 🔴 **`installable` is a security boundary, not a convenience.** A registry is
> somebody else's server. Without the allowlist an item could name any schema
> the app owns and have it written, which is exactly what dossiq's hand-written
> version refused. An absent or empty list therefore refuses **every** install
> rather than permitting every install, so an app that declares a store and
> forgets the allowlist gets refusals, not an open door.
>
> The migration is per app, not a flag day: `Bootstrap` aliases the engine's
> controller only when the leaf app does not define its own, so dossiq keeps
> its hand-written `StoreController` until its own pull request deletes it.
>
> Decisions 1, 2, 4 and 5 are untouched. Discovery, the SSRF guard, the redirect
> refusal, the token handling and the no-registry fallback all stay exactly
> where they were.

This is the seam: **OpenRegister owns discovery, the app owns install.** An app
that finds itself re-implementing search, the SSRF guard, or the outcome
mapping is violating this ADR.

Discovery is shared as a **service, consumed by composition** — an injected
`GenericStoreService` type-hint. There is deliberately **no cross-app controller
base class to subclass.** A first cut of this ADR shipped one; it broke in three
separate places before it reached review, all from the same cause — `extends` is
resolved by the **autoloader**, not the container:

1. **Runtime.** Nextcloud's router `ReflectionClass`es every controller during
   route *matching*, so an absent OpenRegister returns 500 on **every route in
   the consuming app**, not just the store route (the ADR-070/lazy-DI incident
   shape).
2. **Tests.** Leaf apps stub OpenRegister rather than autoloading it, so the
   subclass could not be loaded at all — every test in the class errored before
   running.
3. **Static analysis.** phpstan rejects *"extends unknown class"* and explicitly
   refuses to let it be ignored (`use excludePaths instead`).

An injected type-hint has none of these problems: it is the same shape as the
`ObjectService` dependency leaf controllers already carry, and one stub entry
satisfies static analysis. The ~30 lines a thin `search()` action costs are
cheaper than three infrastructure workarounds, and they keep the failure mode at
"the store page breaks" instead of "the app is dead".

### 4. A store surface is registry-backed or it is not a store

An app MUST NOT label a surface "Store" unless it implements Decision 2,
including the no-registry fallback: with no `registry_url` configured, the page
SHALL render the app's built-in items and make **no network call**. A local-only
card grid is a Templates page, not a Store.

> **Extended 2026-09-03 by [ADR-114](adr-114-app-chrome-is-seven-items.md),
> Decision 4.** Two things this ADR left open are now settled.
>
> **Placement.** A Store entry is `section: "footer"`, order 92. This ADR
> recorded no placement decision, so the fleet grew two conventions: dossiq put
> Store in the footer, integriq, buildiq and hermiq put it in `main`. The
> footer wins and the other three move.
>
> **Presence.** Every app in scope has a Store. This ADR governs what an app may
> *call* a Store and never said an app must have one, so fifteen of nineteen
> shipped without any store surface at all.
>
> Decisions 2, 3 and 4 are untouched. Discovery stays in `GenericStoreService`,
> `install` stays the app's own, and the no-registry fallback above is still the
> only reason a surface may carry the word Store. An app that cannot meet this
> decision does not get the menu entry.

### 5. Store items carry a kind discriminator

A store item SHALL carry a `kind` field naming what installing it does
(`app-template`, `adapter`, `source-template`, `configuration-template`,
`agent-template`, …). The page is `type: "index"`, `viewMode: "cards"`, with
`kind` driving the quick-filters. This is what lets one registry serve several
apps, and it is already how openconnector's `catalog_item` models
adapter/source-template/configuration-template.

### 6. Gate 62 enforces what is now decidable

`hydra-gate-store-plane`, diff-scoped per ADR-020:

- **HARD FAIL** — a menu entry labelled `Catalog`/`Catalogue`/`Marketplace`/
  `App store` whose page is not the `catalogue` concept (Decision 1).
- **HARD FAIL** — a surface labelled "Store" using an icon other than
  `StoreOutline` (Tier A, now enforceable because the label names the concept).
- **HARD FAIL** — an app-local re-implementation of store discovery: a service
  that builds an `/apps/openregister/api/objects/` URL and fetches it outside
  `GenericStoreService` (joins the ADR-022 / gate 23 anti-pattern family).
- **WARN** — a "Templates" surface not using `FileReplaceOutline`, and a
  `catalogue` surface still on a legacy `icon-*` name (opencatalogi).

## Consequences

- The SSRF guard, the redirect refusal, the timeout bounds and the token
  handling exist **once**, in the app that owns the protocol. openbuild's
  dynamic class-string hack and its weaker fallback guard are deleted, not
  copied twice more.
- **hermiq and openconnector gain a real store** — remote registry, search,
  install — for the cost of a descriptor plus an install action, rather than
  each growing its own 331-line proxy.
- **This is a security-relevant refactor of working code.** openbuild's store is
  live and its behaviour is covered by the `RemoteTemplateStoreService` +
  `StoreController` PHPUnit suites. Those suites move with the code and MUST
  pass against `GenericStoreService` before openbuild's copy is deleted;
  openbuild is migrated first precisely so the contract is proven against the
  only existing consumer before a second one is written. The SSRF negative
  controls (private address rejected, non-http(s) scheme rejected, redirect not
  followed) are not optional in that migration.
- openconnector's Catalog is renamed and re-iconed, which **changes its route**
  (`/catalog` → `/store`). Deep links, `deepLinks[]` entries and e2e specs that
  name the old route must be migrated with a redirect, not left to 404.
- opencatalogi keeps the word "Catalogue" — it is the one app genuinely
  entitled to it — and moves off `icon-files` onto `Bookshelf`.
- Apps lose the freedom to ship a "Store" that is really a local list. That is
  the point: today the word promises a registry the user does not get.
- A cross-app dependency is added — every store app now depends on
  OpenRegister's AppHost. This is already true in practice (openbuild calls OR's
  `SecurityService` at runtime and its registry *is* an OR instance); the ADR
  makes it explicit instead of implicit-and-silently-degrading.
- **Each consuming app writes its own thin `search()` action** (~30 lines) and
  its own install action. That duplication is deliberate, and is the price of
  not putting a cross-app `extends` in the fleet's vocabulary — see Decision 3.
  Every app still shares the part that actually matters: the guarded fetch.
- Leaf apps must add a **static-analysis stub** for `GenericStoreService` +
  `StoreDescriptor`, alongside the OR lifecycle and AppHost-settings stubs they
  already carry.
