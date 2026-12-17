# ADR-046: The Portal Contribution Contract

## Status
Accepted (retro-documented)

## Date
2026-08-15 (written); the contract itself has been in force since the
`supplier-portal` change and is implemented in twelve apps.

## Why this document exists at all

**308 files across the fleet cite "ADR-046". The ADR had never been written.**

The number was allocated, the contract was designed, twelve apps implemented
it, its rules were quoted in code comments and enforced by gate-7's own FAIL
text — and the document itself did not exist. `hydra/openspec/architecture/`
went 040…045, 047. Every one of those 308 references was dangling.

That is a worse failure than a wrong decision, because nothing looks wrong. A
reader following the citation finds nothing and assumes they mis-typed. A new
leaf app copies whichever existing provider it finds and inherits that app's
accidents as if they were the contract. The rules below were recovered by
reading the implementation — `PortalContributionRegistry`,
`IPortalContributionProvider`, and the twelve providers — not by inventing
policy after the fact.

## Context

Portaliq is the fleet's portal and headless CMS (ADR-086). The CMS owns pages,
menus and glossary. It does **not** own what the leaf apps do: procest has
cases, shillinq has invoices, pipelinq has quotes, docudesk has documents.

Those surfaces have to reach a portal visitor without Portaliq depending on any
of them, and without a leaf app depending on Portaliq. Two hard requirements
pull in opposite directions:

- a leaf app must be able to publish surfaces into a portal, and
- **a leaf app must keep working with Portaliq absent** — uninstalled, disabled
  or never installed. It is an optional leaf, not a dependency.

## Decision

### 1. Convention over registration

A contributing app declares a class at the conventional FQCN:

```
OCA\{App}\Portal\PortalContributionProvider
```

Portaliq discovers it by walking `IAppManager::getInstalledApps()` and
resolving that name. There is **no registration call**, no event subscription
and no `info.xml` entry — because every one of those would require the leaf app
to reference Portaliq, and a leaf app that references an absent app is a leaf
app that crashes without it.

### 2. Duck-typed, never type-hinted across the boundary

Portaliq calls `getContribution()` after checking `method_exists()`. It does
**not** require the provider to implement a Portaliq interface.

This is the load-bearing half of "optional". A leaf app implementing
`OCA\Portaliq\Contribution\IPortalContributionProvider` fails to autoload the
moment Portaliq is removed — a fatal error at class resolution, in an app that
has nothing to do with portals. Duck typing is what makes the dependency
one-directional in fact and not merely on paper.

`IPortalContributionProvider` exists in Portaliq as *documentation of the
shape*. Leaf apps must not implement it.

### 3. A contribution is a DESCRIPTOR, never data

A contribution declares `label`, `collections`, `actions`, `pages` — "there is
an inbox at this register/schema, reachable by this audience". It never carries
rows.

This is why the aggregate is safe to serve from a publicly cacheable endpoint,
and it is the distinction the whole security posture rests on. Data is fetched
later, per visitor, through subject-scoped readers that enforce the tenant
boundary on every read.

### 4. Two aggregates, and they must never meet

| | `aggregateAnonymous()` | `aggregateFor($subject)` |
| --- | --- | --- |
| Asks providers for | anonymous-only entries | entries for that subject's audience + trust |
| Served by | `/api/content/contributions` | `/api/contributions` |
| Cache policy | `public, max-age=…` | `private, no-store` |

Serving a subject-scoped aggregate from the public endpoint pools one
visitor's surfaces into a shared CDN slot. The leak happens at the edge, where
the installation's own logs never look. The two endpoints exist so the mistake
is structural rather than a matter of care.

### 5. A provider failure is contained

A provider that throws, returns junk, or fails normalisation is logged and
**skipped**. It costs its own surface, never the portal. Third-party code
reached by convention will eventually be broken code; a portal that dies with
it would make every leaf app a single point of failure for every tenant.

### 6. Portal targeting is opt-in narrowing

A contribution may declare `portals: ['slug', …]`.

- **absent** → appears on every portal (the ADR-046 promise: providers written
  before targeting existed keep working, unedited)
- **present** → appears only on the named portals
- **empty list** → appears nowhere (a deliberate park, distinct from absent)
- **malformed** → appears nowhere (fail closed, ADR-005; a provider that meant
  to narrow and typed the shape wrong must not be published everywhere)

The target list is stripped before the response is served, so one portal's
response never names another portal's slug.

## Consequences

- Portaliq depends on no leaf app; no leaf app depends on Portaliq. Verified by
  each provider's own unit tests, which construct it with Portaliq absent.
- The contract cannot be enforced by a type system. It is enforced by tests on
  both sides and by the registry's defensive reads.
- A provider that accepts a subject and ignores it is not detectable from
  Portaliq's side. This residual is stated rather than hidden.

## Related

ADR-005 (fail-closed), ADR-022 / ADR-070 (OpenRegister-backed persistence),
ADR-082 (public-endpoint throttling), ADR-084 (the built-in renderer),
ADR-086 (Portaliq as headless CMS).

Implemented in: portaliq (`lib/Contribution/`), and providers in larpingapp,
softwarecatalog, procest, pipelinq, shillinq, docudesk and others.
