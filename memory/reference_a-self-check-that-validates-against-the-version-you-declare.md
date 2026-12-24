---
name: a-self-check-that-validates-against-the-version-you-declare
description: "opencatalogi validates its own DiWoo output against the schema URL it itself emits (0.9.1, superseded by 0.9.8), so a stale version self-certifies and the readiness report stays green"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-probe-design
  visibility: public
---

**The shape.** A conformance self-check that resolves the schema from the document's own declared
`schemaLocation` can never detect that the declared version is wrong. It validates the document
against the rules the document chose for itself, and reports green. The check is circular, and the
greener it is the less it proves.

**Measured 2026-10-04, opencatalogi.** `lib/Service/SitemapService.php:312` is the only DiWoo
version string in the whole codebase: `https://standaarden.overheid.nl/diwoo/metadata/0.9.1/xsd/diwoo-metadata.xsd`.
`WooReadinessService::checkDiwooXsd` fetches a rendered sample and validates it against exactly that
location. The current standard, verified on standaarden.overheid.nl, is **v0.9.8**, released August
2025, and it added a required MDTO alternative inside `diwoo:Document`. So our documents may be
invalid against the standard the national harvester applies, and our own harvester-readiness report
says we are fine.

🔑 **The fix is not a version bump.** The bump is a one-line change that will go stale again. The
defect is that the version is a literal in the renderer and the validator trusts the renderer. A
check that could fail needs a version the product did NOT choose: the standard's own index of current
versions, or a pinned expectation that a test asserts against the published standard.

**The generalisation, and where else it bites.** Any self-test whose expected value is read from the
thing under test. A schema validated against its own `$schema`. An API contract test generated from
the implementation. A sitemap checked against the sitemap the app just wrote. In each case the
instrument and the subject are the same object, which is the failure in
[[the-instrument-answers-about-something-adjacent]] with the adjacency reduced to zero.

**The control that separates them.** Ask the authority, not the artefact. For a standard that means
fetching the standard's version index and comparing. Note what the authority will not tell you:
standaarden.overheid.nl says v0.9.8 is `de huidige versie` and states **no date from which it is
mandatory**, so "are we compliant" has no mechanical answer and "are we current" does.

**Comparison worth keeping.** GPP-Woo's live deployment at open.groningen.nl emits **no
`xsi:schemaLocation` at all**. That fails differently and less dangerously: a validator must be told
out of band which schema applies, so nothing self-certifies. Declaring a stale version is worse than
declaring none, because only the first one produces a green check. Related:
a private note.
