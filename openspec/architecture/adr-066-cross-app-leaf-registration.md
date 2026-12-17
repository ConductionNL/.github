# ADR-066: Narrow lifting of the ADR-041 moratorium — sibling apps may contribute leaf providers via a typed collect-event (render-and-read only)

## Status

Accepted

> Accepted 2026-07-25. **Amends ADR-041** (Cross-App Commands via Events) — it
> does not supersede it. This ADR lifts, narrowly and with a hard boundary, the
> one clause ADR-041 left open: the moratorium on extending the OpenRegister
> integration registry with cross-app contribution. Everything else in ADR-041
> stands unchanged — cross-app *commands* remain typed `IEventDispatcher`
> events, and gate-27 (`no-phantom-cross-app-rpc`) keeps forbidding the registry
> as an RPC bus. Ratifies the OpenRegister change `app-leaf-provider-registration`
> (openregister PR#2102) and unblocks the hermiq agent-leaf (hermiq PR#38).
>
> **Amended 2026-07-26** by two follow-ups: (a) decision #7 adds the
> `renderMode: 'mount'` render escape hatch so a render-surface leaf can cross a
> Vue major (openregister `leaf-mount-render-escape-hatch`, PR#2127); (b)
> decision #6 flips from *deferred* to **resolved — coexist**, on the
> `IReferenceProvider` convergence question (openregister
> `leaf-reference-provider-convergence`, PR#2119).

## Date

2026-07-25

## Context

ADR-041 settled how a Conduction app invokes a *business action* in a sibling
app: a typed `XxxRequestedEvent` with a synchronous result slot (and an
`XxxConcludedEvent` for async terminal outcomes), dispatched via
`IEventDispatcher` and handled by a listener running in the target app's DI
context. It also drew a hard line the other way: the OpenRegister integration
registry (ADR-019, the *leaf* system) is **not** a cross-app RPC bus, and
gate-27 mechanically forbids the phantom patterns authors reached for
(`->getLeaf(...)`, `$registry->call('<app>', ...)`, a phantom
`OCA\OpenRegister\Service\IntegrationService`, a server-side `IClientService`
POST to a sibling's `#[NoAdminRequired]` route used as RPC).

In closing the command question, ADR-041 left one adjacent question explicitly
**undecided**. Its integration-registry analysis observed that the leaf system
is OpenRegister-internal — *"Every provider is registered inside OpenRegister's
own `Application::boot()` (`addProvider(...)`). There is no event, hook, or DI
mechanism for a sibling NC app to contribute a leaf"* — and its `getStorageStrategy()`
enum has `local` (data in OR) and `external` (OpenConnector HTTP) but no *"local
to another NC app."* ADR-041 deferred whether to close that gap. The exact
moratorium clause (ADR-041 → Consequences):

> **Deferred open question:** OR integration-registry ↔ `IReferenceProvider`
> convergence (own investigation change). Until decided, do not extend the OR
> registry with cross-app contribution.

That clause is the one this ADR lifts — narrowly.

Two concrete drivers now need it:

1. **Apps offering data to an OpenRegister object.** A sibling app holds data
   *about* an object (notes, annotations, app-owned records) in its own store
   and wants to surface a read-list — and optionally an append — on the object,
   exactly as the built-in files / notes / calendar leaves already aggregate
   another NC subsystem's data onto an object. Today that pattern is closed to
   siblings: only leaves OpenRegister boots itself can do it.

2. **Apps contributing a render surface.** The JS half of this is *already*
   shipped and unspecified: `@conduction/nextcloud-vue`'s `registerIntegration()`
   plus the `window.OCA.OpenRegister.integrations` stub-queue lets a leaf app's
   bundle register a tab/widget cross-app regardless of load order. The server
   knows nothing about it, and nothing ties a JS registration back to a
   server-declared capability.

The OpenRegister change `app-leaf-provider-registration` (PR#2102) closes both
with **one** cross-app seam: a typed collect-event `RegisterLeafProvidersEvent`
(mirroring the already-accepted `RegisterMcpToolProvidersEvent` line-for-line),
a server-side `LeafDescriptor` (availability + capability metadata, no Vue
components), and a new `app-local` storage strategy for data that lives in the
contributing app's own store. It reserves a `kinds` set — `render-surface`,
`data-provider`, `agent-runner` — of which only the first two are activated
here; `agent-runner` is a forward reference defined by hermiq PR#38.

Because that change extends the OR registry with cross-app contribution, it sits
squarely on the clause ADR-041 froze. It must not proceed on an implementer's
say-so: lifting an org-wide moratorium is a governance decision. This ADR is
that decision.

### Why a collect-event is not the thing ADR-041 rejected

This is the crux of the ratification, so state it precisely.

ADR-041 rejected the registry as a **command / delegation bus** — the shape
*"do this one thing in app Y"* (`$registry->call('decidesk', 'createDecision', …)`).
Its own words: *"A provider registry answers 'give me all the X providers'
(collect), not 'do this one thing in app Y' (command)."* And in its rejected
alternatives: *"Bespoke `RegisterIntegrationProvidersEvent` so sibling apps
register leaves — rejected … a provider registry is the wrong shape for a
command."* The operative words are **for a command**. ADR-041 rejected the
provider-collection shape *when used to carry a command*; it did not rule that
provider-collection is illegitimate as such.

`RegisterLeafProvidersEvent` is a collect-event. It answers *"give me every
provider so I can render / read"* — the exact shape ADR-041 blesses for events,
and byte-for-byte the shape of `RegisterMcpToolProvidersEvent`, which the fleet
already accepts as a non-command collect-event. It carries **no verb, no handler,
no delegation target**. A `LeafDescriptor` is availability + capability
metadata; an `app-local` `IntegrationProvider` exposes `list` (read) and an
optional `create` (append a note against *this* object) — CRUD over the linked
entity, never an invocation of a business action in the sibling app.

So the collect-event is not a re-litigation of ADR-041's rejection: it is on the
*collect* side of the collect-vs-command line ADR-041 itself drew, and the
render-and-read boundary below is what pins it there permanently.

## Decision

1. **Lift the moratorium narrowly.** Sibling Nextcloud apps MAY contribute leaf
   providers to the OpenRegister integration registry via the typed collect-event
   `RegisterLeafProvidersEvent`. The lift is scoped to exactly two leaf kinds:
   - **`render-surface`** — a tab/widget rendered alongside an OR object. The
     server declares a `LeafDescriptor`; the Vue components stay in the app's own
     bundle and register through the existing JS `registerIntegration()` path,
     correlated to the descriptor by a shared `id`.
   - **`data-provider`** — an `IntegrationProvider` with `getStorageStrategy() ===
     'app-local'`, serving a read `list` (and optional `create` append) of the
     app's own data against `(register, schema, objectId)`, running in the
     contributing app's DI context.

   No other extension of the registry with cross-app contribution is authorised
   by this ADR.

2. **The render-and-read boundary is HARD — and is what keeps ADR-041 intact.**
   A leaf descriptor and its provider expose **no verb, command, or handler**. A
   `data-provider` reads linked things and may append a note; it MUST NOT invoke
   a business action in the sibling app. Cross-app *commands* continue to go
   through typed `*RequestedEvent` / `*ConcludedEvent` contracts (ADR-041,
   unchanged). The leaf seam is a render-and-read channel, permanently. Any
   future desire to make a leaf *do* something in another app is out of scope
   here and routes back through ADR-041's event recipe.

3. **gate-27 stays as-is; no carve-out is needed.** gate-27
   (`no-phantom-cross-app-rpc`) matches RPC *verbs and phantom targets*
   (`->getLeaf(`, `->call('<fleetAppId>', …)`, the non-existent
   `OCA\OpenRegister\Service\IntegrationService`, a session-stripping
   `IClientService` POST to a sibling route). Legitimate collect-event
   registration uses **none** of those tokens — it uses `IEventListener`,
   `dispatchTyped(new RegisterLeafProvidersEvent(...))`, and
   `IntegrationRegistry::addProvider($descriptor)`. So the gate does not
   false-positive on the new seam, and loosening it would only re-open the RPC
   hole it exists to close. The boundary in decision #2, not a gate change, is
   what makes the collect-event safe. (See *Consequences* for the analysis and
   the one forward-looking note.)

4. **Parity correlation is a gate-24 concern, not gate-27.** ADR-019's hard rule
   — a `render-surface` leaf must ship both a tab and a widget — extends
   cross-app: a descriptor declaring `render-surface` MUST have a JS registration
   under the same `id` supplying both. That correlation is enforced by the
   `integration-parity` gate (gate-24), which should learn the descriptor↔JS
   `id` check. This ADR records the requirement; the gate change is tracked with
   the OpenRegister + `@conduction/nextcloud-vue` changes. (Amended 2026-07-26 —
   see decision #7: the required render pair is keyed on the leaf's declared
   `renderMode`; for a `mount`-mode leaf it is `mount` + `unmount`, not tab +
   widget, and the server descriptor's `renderMode` MUST equal the JS
   registration's under the shared `id`.)

5. **`agent-runner` is reserved, not activated.** The `agent-runner` kind is a
   forward reference on the descriptor. An agent-runner leaf (hermiq, PR#38) is
   render-and-read *as a leaf*: the descriptor makes it discoverable and the
   widget renders it. **Running the agent is a command and stays ADR-041** — it
   is invoked through a typed `AgentRunRequestedEvent`, never through the
   registry. The leaf is render; the run is an event. This ADR does not authorise
   any command capability on a leaf, agent-runner included.

6. **IReferenceProvider convergence — RESOLVED: coexist (2026-07-26).**
   ADR-041 paired the moratorium with an open question about converging OR's
   read-only cross-app render onto Nextcloud's native `IReferenceProvider`; this
   decision originally carried it as *deferred*. The dedicated investigation
   `leaf-reference-provider-convergence` (openregister PR#2119) compared the two
   contracts and found a **structural dealbreaker: a leaf and an
   `IReferenceProvider` are not unifiable.** An `app-local` data-provider leaf
   keys on an OR object `(register, schema, objectId)`, returns an object-scoped
   **collection** (`list(...)`), and MAY **append** (`create(...)`, the notes
   case); Nextcloud's `IReferenceProvider` keys on a reference string and returns
   exactly **one** read-only `IReference` (`resolveReference(...)`) with no
   mutation. They answer different questions and serve different shapes, so they
   cannot collapse onto a single mechanism. **Decision: OpenRegister supports
   both side by side.** A leaf is **not** required to be an `IReferenceProvider`,
   and an `IReferenceProvider` is **not** required to be a leaf; an author-facing
   boundary rule keeps the one narrow render overlap deterministic. A thin
   *bridge* — surfacing an existing `IReferenceProvider` as a leaf's
   single-entity render — is recorded as a named-but-unbuilt future option, not
   adopted here (no driver needs it, and it would add a second registration
   path). This resolves the question ADR-041 deferred and this ADR originally
   carried.

7. **Render may cross a Vue major via a mount hand-off (amendment, 2026-07-26).**
   The render-and-read boundary permits a `render-surface` leaf to render EITHER
   as a Single File Component interpreted by the host's Vue runtime
   (`renderMode: 'component'`, the default — for same-Vue-major leaves and
   nc-vue built-ins) **OR** by supplying a `mount(el, props)` / `unmount(el)`
   pair (`renderMode: 'mount'`) that the host invokes against a bare, host-owned
   DOM element. In mount mode the leaf instantiates its own framework inside that
   element, so a leaf built against a **different Vue major** than the host still
   renders — the DOM element is the neutral hand-off boundary. This is a
   **render affordance only**: a mount surface renders read/append UI under the
   identical constraints as an SFC tab/widget, it invokes **no verb** in the host,
   and cross-app *commands* remain ADR-041 typed events (gate-27 continues to
   forbid `->getLeaf(...)` and `$registry->call(...)`; a mount surface trips none
   of it). The host MUST isolate a leaf mount failure to that leaf's own
   container — one leaf's throwing `mount` cannot blank the sidebar, the detail
   page, or the sibling widgets. Parity (ADR-019, decision #4) is **preserved and
   made renderMode-aware**: a `render-surface` leaf MUST declare a **complete
   render pair for its declared `renderMode`** — `tab` + `widget` for
   `component`, `mount` + `unmount` for `mount` — and the server descriptor's
   `renderMode` MUST equal the JS registration's `renderMode` under the shared
   `id`. Ratifies openregister change `leaf-mount-render-escape-hatch` (PR#2127);
   the `integration-parity` gate (gate-24) learns the renderMode-keyed pair check.

## Consequences

### Now allowed

- A sibling app registers one `IEventListener` on `RegisterLeafProvidersEvent`
  and contributes a `LeafDescriptor` and, when it offers data, an `app-local`
  `IntegrationProvider`. This is the sanctioned "apps hook themselves into
  OpenRegister" seam. openregister PR#2102 may proceed to implementation.
- App-owned data (the canonical case: notes on an object — a `list` plus an
  optional `create`) surfaces on OR objects without the data ever living in
  OpenRegister; OR routes the call into the app's DI context.
- The already-shipped JS `registerIntegration()` render path is now *specified*
  as the render-surface half of the leaf contract, bound to the server
  descriptor by shared `id`.
- hermiq PR#38 may register its `agent-runner` leaf (descriptor + widget) — its
  render/discovery half is unblocked; its run path was already legal under
  ADR-041.

### Still forbidden

- Using a leaf descriptor or provider to invoke a business action in a sibling
  app. Commands remain ADR-041 typed events.
- The phantom patterns gate-27 bans: `->getLeaf(`, `$registry->call('<app>', …)`,
  the phantom `IntegrationService` class, session-stripping server-side HTTP RPC
  to a sibling route. Unchanged.
- Extending the registry with any cross-app contribution beyond the
  `render-surface` and `data-provider` kinds scoped in decision #1.

### Gate-27 recommendation (analysed, no change recommended)

gate-27 needs **no carve-out or refinement** for this lift. Its matcher (rules
A–E in `scripts/lib/check_phantom_cross_app_rpc.py`) keys on RPC verbs and
phantom targets, not on registry-contribution tokens. `RegisterLeafProvidersEvent`
dispatch, `IEventListener` implementations, and `IntegrationRegistry::addProvider(...)`
match none of the five rules, so no false-positive is possible on the new seam —
verified against the current matcher. Recommendation: **leave gate-27 unchanged.**
Any loosening would re-open exactly the RPC hole ADR-041 closed. One
forward-looking note for implementers: an `app-local` provider's optional
append-write must be a plain `create(...)` on the `IntegrationProvider` contract;
it must **not** be named or shaped as a `->call('<app>', ...)` dispatch, which
would (correctly) trip gate-27 rule B. The gate staying strict is a feature — it
keeps the render-and-read boundary mechanically honest.

### Cross-app / governance

- The parity gate (gate-24, `integration-parity`) gains a cross-app
  descriptor↔JS `id` correlation for `render-surface` leaves. Tracked with the
  OpenRegister + `@conduction/nextcloud-vue` changes, not landed by this ADR.
- Discovery: registered descriptors surface through OpenRegister's OCS
  capabilities so admin UI and manifest apps can enumerate leaves without loading
  any app's JS bundle. A throwing listener costs its own leaf only (the same
  non-fatal contract MCP discovery uses); one broken app cannot strip leaves from
  the instance.

### What the user should weigh before the leaf code is built

- **The boundary is a discipline, not a type-system guarantee.** Nothing in PHP
  stops a `data-provider`'s `create()` from being written to reach into a sibling
  app and *do* something beyond appending its own record. The render-and-read
  boundary is enforced by review + gate-27's verb matcher, not by the compiler.
  Reviewers must treat any `app-local` provider whose write does more than persist
  the leaf's own linked entity as an ADR-041 violation dressed as a leaf.
- **Two registration mechanisms now coexist** for one release: built-in leaves
  keep booting in `bootBuiltinIntegrationProviders()`; sibling leaves arrive via
  the event. This is the same transitional coexistence the MCP event ran; it is
  intended, but it means "where is this leaf registered?" has two answers until
  the built-ins optionally migrate.
- **Discovery-vs-render split is real surface.** A leaf is discoverable server-
  side (descriptor) even when its JS has not loaded on the current page. The
  parity gate is what keeps a discoverable `render-surface` leaf from being a
  phantom with no widget — it must land with the OR change, or a descriptor can
  advertise a render surface that never renders.
- **IReferenceProvider convergence is now answered (2026-07-26): coexist.** The
  follow-up investigation (openregister PR#2119) ran and found the two mechanisms
  structurally non-unifiable — an object-scoped collection with optional append
  versus a single read-only reference resolver. OR keeps **both** side by side
  behind an author-facing boundary rule; a leaf need not be an
  `IReferenceProvider` and vice-versa. See decision #6.

## Alternatives considered

- **Leave the ADR-041 moratorium in place; block PR#2102.** Rejected: the two
  drivers (app-owned data on objects, specified cross-app render) are real and
  the JS render half already ships unspecified. The moratorium was explicitly a
  *"until decided"* hold, not a permanent ban; this is the decision.
- **Lift broadly — allow any cross-app contribution to the registry.** Rejected:
  re-opens the command-bus hazard ADR-041 closed. The narrow render-and-read
  scope is the whole point.
- **Reuse `IReferenceProvider` now instead of extending the OR registry.**
  Rejected *for this change*: `IReferenceProvider` cannot express tab/widget
  parity or linked-entity CRUD. The follow-up investigation (PR#2119) has since
  closed the convergence question as **coexist** — the two are structurally
  non-unifiable and OR keeps both (decision #6).
- **Relax gate-27 to whitelist the new registration calls.** Rejected as
  unnecessary and harmful: the matcher does not fire on the new seam, and
  loosening it weakens the RPC ban. The boundary lives in the contract shape, not
  the gate.

## Related

- **ADR-041** — Cross-App Commands via Events — **amended** by this ADR (its
  moratorium clause is lifted narrowly; a status note points here). Command
  mechanism, gate-27, and the collect-vs-command line all stand.
- **ADR-019** — Integration Registry (the leaf system) — the render/link contract
  this extends cross-app; tab+widget parity preserved and extended.
- **ADR-013** — Container pool / first-wins collision policy — duplicate leaf id:
  first registration wins.
- **ADR-022** — Apps consume OpenRegister abstractions — the leaf seam is the
  data/render instance of this principle across app boundaries.
- **ADR-048** — Cross-app object references resolve by canonical semantic type —
  adjacent cross-app reference mechanism on the same registry.
- Implementation: openregister change `app-leaf-provider-registration` (PR#2102);
  hermiq agent-leaf (PR#38); `@conduction/nextcloud-vue` render-surface
  formalisation + `integration-parity` gate extension (coordinated changes).
- **Amendment (decision #7):** openregister change
  `leaf-mount-render-escape-hatch` (PR#2127) — the `renderMode: 'mount'`
  cross-Vue-major render hand-off and its `CnObjectSidebar` / `CnDetailPage` /
  `CnDashboardPage` host lifecycle.
- **Amendment (decision #6):** openregister change
  `leaf-reference-provider-convergence` (PR#2119) — the investigation that
  resolved the `IReferenceProvider` question as *coexist*.
- Precedent: `RegisterMcpToolProvidersEvent` — the accepted typed collect-event
  whose shape `RegisterLeafProvidersEvent` mirrors.
