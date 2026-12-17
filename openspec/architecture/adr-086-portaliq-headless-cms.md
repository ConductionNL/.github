# ADR-086: Portaliq Is the Fleet's Headless CMS

## Status
Proposed

## Date
2026-08-15 (Portaliq phase two)

## Context

The fleet publishes public content from at least four unrelated places:

- **OpenCatalogi** owns the public-site CMS: `menu` and `page` OpenRegister
  objects, `MenusController` / `PagesController`, a glossary
  (`GlossaryController`, `GlossaryIndex.vue`, `ViewGlossaryModal.vue`), and 31
  frontend files of CRUD UI.
- **`tilburg-woo-ui`** renders that content as a 490-file React SPA, forked per
  tenant across ten municipalities.
- **Portaliq** serves a supplier/citizen portal from a bespoke React bundle,
  with its own page model unrelated to OpenCatalogi's.
- **Docusaurus** — 10+ sites in the working tree (`conduction-website`,
  `nldesign/docs`, `opencatalogi/docs`, `openconnector/docs`, `doriath/docs`,
  `larpingapp/docs`, `openwoo-app-website`, `nextcloud-app-template/docs`, …) —
  each authoring its content as markdown files in its own repository.

Four content models, four editorial surfaces, no shared API. Adding a page to
"the website" means knowing which of the four a reader will hit.

### What is measurably missing

- **Multi-site.** There is no website entity anywhere. White-labelling exists,
  but it is keyed on the **Organisation**: `PortalPageController::index()`
  resolves a runtime config through `PortalOrganisationConfigService::resolve()`
  from a `?org=` slug, and derives `frame-ancestors` per tenant from that
  config. (An earlier draft of this ADR described that work as unimplemented,
  quoting the `portal-white-label-runtime-config` proposal — which described
  the problem *before* it was fixed. Verified in the working tree on
  2026-08-15: the service exists, the wildcard `frame-ancestors` is gone, and
  the tenant default is deny.)

  What is missing is a level below the tenant. One Organisation gets one look,
  one identity-provider configuration and one set of embed origins, so a
  municipality cannot run a public site and a supplier portal with different
  branding, different authentication and different domains — which is exactly
  what `tilburg-woo-ui` is forked ten ways to do. Resolution is also by an
  explicit `?org=` parameter rather than by the host the visitor typed, so
  custom domains have nothing to attach to.
- **Caching.** OpenCatalogi has exactly one cache in the entire app:
  `createDistributed('opencatalogi_catalogs')`, keyed by catalog slug.
  `MenusController` and `PagesController` have **none**. The public content
  path — the one hit by every anonymous visitor on every page load — is
  uncached.
- **Markdown.** Most Docusaurus content is markdown; the fleet's page model is
  a widget grid. nc-vue already ships a `wiki` page type (`CnWikiPage`,
  `cnRenderMarkdown`) and a `wiki-renderer` built-in widget key, but neither is
  wired into a CMS.
- **Per-site authentication.** Portaliq's runtime-config default carries
  `idp: null` and nothing resolves it. There is no way to say "this site is
  fully public", "this one uses Nextcloud accounts", "this one uses OIDC".

## Decision

**Portaliq is the fleet's CMS. It is headless first: its content API is the
product, and every renderer — including Portaliq's own portal — is a consumer
of that API.**

### 1. Headless first

The content API is the contract. Portaliq ships a built-in renderer (ADR-084)
for clients who do not bring their own front-end, and that renderer has **no
privileged access**: it reads the same public API a Docusaurus build or a
third-party front-end reads. A capability reachable only through the built-in
portal is a defect in the API.

### 2. `website` is a first-class object; an Organisation may have several

A `website` owns its domain(s), its menu tree, its pages, its theme reference,
its authentication configuration, its locale set, and its publication status.
An Organisation may run several — a public site, a supplier portal, a docs
site — each branded and authenticated differently. Every content object belongs
to exactly one website; **an unscoped content query is a bug, not a
convenience.**

This **extends** the existing white-label-on-Organisation implementation
rather than replacing it. `PortalOrganisationConfigService` already resolves
name, logo, theme, IdP config, feature flags and embed origins per tenant;
those fields move down one level to the `website`, and an Organisation with a
single website behaves exactly as it does today. What is new is that a tenant
may have more than one, and that a site is reachable at its own verified
hostname instead of only through a `?org=` parameter.

### 3. The content model

| Object | Purpose |
| --- | --- |
| `website` | Site identity: domains, theme, auth, locales, status |
| `menu` | Navigation tree, two levels, scoped to a website |
| `page` | A page: route, title, SEO metadata, body (see §4) |
| `glossaryTerm` | Begrippenlijst entry: term, definition, synonyms, source, relations |
| `media` | Uploaded assets, referenced by pages |

All are OpenRegister objects (ADR-022, ADR-070), inheriting RBAC, audit trail,
versioning and multi-tenancy. `menu`, `page` and the glossary move from
OpenCatalogi rather than being invented; the existing two-level `TMenuItem`
shape with `order`, `icon`, `groups`, `hideBeforeLogin`/`hideAfterLogin` is
preserved so no data migration is needed.

### 4. A page body is a grid **or** markdown

`page.body` declares `type: "grid" | "markdown"`.

- **grid** — manifest v2 `widgets[]` placement (`$defs.widgetEntry`, 12
  columns), identical to OpenBuild's. Nothing new.
- **markdown** — a markdown document, rendered by the existing
  `cnRenderMarkdown` path and served as raw markdown over the API so a
  Docusaurus build can consume it without an HTML round-trip.

Additionally a **markdown widget** exists, so a grid page can contain prose
blocks. The two body types are not a hierarchy: a documentation site is
markdown-first, a landing page is grid-first, and both are pages.

### 5. The begrippenlijst is content, not a feature of one app

`glossaryTerm` is a website-scoped content type with term, definition,
synonyms, source reference and relations to other terms. A renderer MAY
auto-link occurrences of a term in page prose to its definition. It moves out
of OpenCatalogi with the rest of the CMS.

### 6. Theming comes from themiq

Portaliq requires **two** apps: OpenRegister for data, and **themiq** (the app
currently named `nldesign`, renamed under the fleet's `-iq` convention) for
corporate themes. A `website` references a themiq theme; it does not carry its
own token set. Portaliq MUST NOT ship a second theming mechanism.

The renaming is a separate change. Until it lands, "themiq" and "nldesign"
denote the same app.

### 7. NL Design works with Vue through tokens and CSS, not components

Measured in the working tree: `@utrecht` ships **95 `-css` packages and 17
`-react` packages**, and no Vue or web-component build. The portable layer of
NL Design System is design tokens plus component CSS — both
framework-agnostic. React bindings cover under a fifth of the components and
are not the system.

Therefore Vue is not a compromise here: the fleet consumes tokens (already
does — that is what the per-variant theme CSS is) and applies NL Design
component classes to nc-vue components. **nc-vue components and Pinia stores
are reused unchanged**; NL Design conformance is a styling and markup-semantics
concern, not a component-library dependency. A React component library is not
introduced to satisfy it.

### 8. Authentication is declared per website

A `website` declares its authentication mode. Modes are pluggable and a site
may enable more than one:

| Mode | Meaning |
| --- | --- |
| `public` | No authentication; anonymous readers only |
| `nextcloud` | Reuses the host Nextcloud user base |
| `local` | The website's own account store (portal accounts) |
| `oidc` | Any OIDC/OAuth2 provider — Google, Microsoft, Keycloak, … |
| `digid` / `eherkenning` / `eidas` | Dutch government identity, with `minTrust` |

Absent or unparseable configuration fails closed to `public` **read-only**:
never to an authenticated-looking session, and never granting write. Each
site's session is scoped to that site — a session minted for one website is not
valid on another.

### 9. Caching is Portaliq's responsibility, at the API edge

Public content reads SHALL be cached, keyed by website + route + locale +
audience, and invalidated on the content object's write event rather than by
expiry alone. This is the layer OpenCatalogi never had for menus and pages.

Cache keys MUST include the audience (anonymous vs authenticated). **A cache
that ignores audience serves an authenticated visitor's page to an anonymous
one** — the failure mode that makes caching a security concern and not only a
performance one.

### 10. Leaf apps keep contributing through the existing contract

procest, pipelinq and shillinq already ship
`lib/Portal/PortalContributionProvider.php`. That contract (ADR-046) is
unchanged; a contribution now targets a `website`. A leaf contributes pages and
collections; it does not own site identity, navigation, theme or auth.

### 11. A website is reached at its own domain, and must prove it owns it

A `website` declares `domains[]`. A request is routed to a website by its
`Host` header; an unknown host resolves to no website and returns 404, never to
a default site (which would serve one tenant's content under another tenant's
domain).

**A tenant MUST prove control of a domain before it is bound.** Binding is a
two-step: the tenant adds a Portaliq-issued verification record
(`TXT _portaliq-verify.<domain>` with a per-website nonce), Portaliq resolves
it, and only then does the domain become live. Without this, any tenant can
claim `portal.<someone-else>.com` and Portaliq will happily serve content for
it the moment DNS points anywhere.

Operationally, a customer publishes at `portal.<company>.com` by pointing DNS
at the Portaliq origin — a `CNAME` to the platform host in the normal case, or
`A`/`AAAA` where a CNAME at that label is not possible. TLS terminates either
at a CDN (Cloudflare proxied, with an authenticated origin pull) or at the
origin (ACME). Both are supported; neither is required. The concrete recipes
live in `docs/operations/custom-domains.md` rather than in this ADR.

Two constraints follow from putting a CDN in front of §9's cache:

- **A CDN MUST NOT cache an authenticated response.** Portaliq marks
  per-visitor responses `Cache-Control: private, no-store` and only marks
  anonymous content publicly cacheable. A CDN that caches by URL alone,
  ignoring audience, reproduces at the edge exactly the leak §9 guards against
  in the application — and does it where we cannot see it.
- **`frame-ancestors` moves from the tenant to the website.** The controller
  already builds it per Organisation and already defaults to deny; the same
  logic reads the resolved `website` instead, so two sites of one tenant can
  have different embedders.

Nextcloud's own `trusted_domains` and `overwrite.cli.url` must include the
custom domain, or the portal renders with URLs pointing at the platform host —
a failure that looks like a styling problem and is actually a routing one.

## Consequences

- One editorial surface for public content across the fleet; Docusaurus sites
  become renderers rather than parallel content stores.
- A tenant can run several branded, differently-authenticated sites without a
  fork — the thing `tilburg-woo-ui` exists to do today.
- The unimplemented white-label requirement is superseded by something with a
  home, and the `frame-ancestors: '*'` hole is closed as part of giving a
  website its own configuration.
- **Portaliq becomes a public-content read path under load.** It inherits the
  operational burden — caching, invalidation, throttling (ADR-082) — that
  OpenCatalogi never carried because nothing cached menus or pages.
- **Cache correctness becomes a security property.** §9's audience-keying is
  the guard; it needs a test that a cached anonymous response is never served
  to an authenticated request and vice versa.
- Portaliq gains a second hard dependency (themiq). An install without it must
  fail with a clear message, not render unthemed.
- **Custom domains make Portaliq a multi-tenant host.** Unverified domain
  binding would let one tenant serve content under another's name; the
  verification step in §11 is load-bearing, not paperwork. A CDN in front adds
  a cache we do not control, which is why audience-correct cache headers matter
  more than the cache itself.
- OpenCatalogi loses a capability it currently owns. That is the point, but it
  means a deprecation window and a proxy that must actually be removed later.

## Enforcement

- A content query without a website scope is a review-blocking finding.
- A gate rejects a second theming mechanism in Portaliq (token sets, CSS
  variables defined outside a themiq theme).
- A gate rejects a React component-library dependency in Portaliq (ADR-084's
  no-`.jsx` gate, extended to `@*/…-react` packages).
- The cache is covered by a control pair: an anonymous request and an
  authenticated request for the same route must not share a cache entry, proven
  by making the test fail first with the audience key removed.
- Every renderer, including the built-in portal, is exercised against the
  public API only. A test that reaches into Portaliq's internals to render is
  not evidence that the headless contract holds.

## Related

- ADR-084 — the built-in renderer for this CMS
- ADR-085 — forms and journeys, the intake half of the same portal
- ADR-046 — the portal contribution contract leaves keep using
- ADR-022 / ADR-070 — OR abstractions and OR-backed persistence
- ADR-010 — NL Design System
- ADR-005 — fail-closed security; ADR-081 / ADR-082 — public surface placement
  and throttling
