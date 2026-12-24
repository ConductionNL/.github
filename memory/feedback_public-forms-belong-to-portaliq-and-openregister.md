---
name: public-forms-belong-to-portaliq-and-openregister
description: "Citizen-facing / public forms are NOT an OpenBuild feature — rendering is Portaliq, external object creation is already in OpenRegister"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 62006e25-8bbc-4e3a-89d5-a641e6a874e7
  modified: 2026-07-25T07:37:03.650Z
  hub: working-style
  visibility: public
---

Public / citizen-facing forms must NOT be built as an OpenBuild feature. Two existing owners already cover it:

- **Citizen-facing pages = Portaliq.** Portaliq is the portal app for anonymous/citizen surfaces (`PortalPageController`, `SessionController`, `ContributionController`, all `#[PublicPage]`). Public rendering of a form/page for someone with no Nextcloud identity is Portaliq's domain.
- **External users creating objects = OpenRegister, already shipped.** OR has `CaseTokenController::resolve` (`#[PublicPage]`, "a citizen resolves a token anonymously") and `FormLinkService`/`FormLinksController` (`linkFormSubmission`, `createAndLinkForm`, `getAvailableForms`) that link **Nextcloud Forms** submissions into OR objects — which then get picked up by the flow engine. Do not build a ShareToken model or a `PublicSubmissionService` owner-context write path; that duplicates CaseToken + FormLink (ADR-022 consume-OR violation).

**Why:** OpenBuild builds internal manifest-defined virtual apps; anonymous/citizen surfaces and external object intake are separate context apps' responsibilities. Putting them in OpenBuild is both an ADR-022 rebuild-of-OR-capability violation and a domain-boundary violation.

🔑 **Anonymous forms are NOT gated by DigiD/eHerkenning.** Those are optional authenticators for higher trust levels; anonymous (no session, no authenticator) form submission in Portaliq is a first-class, available-now mode. A portalPage/action declares `anonymous`/`minTrust:0`; the `#[PublicPage]` submit path must accept it without a bearer session and write to OR via `authorization.create:['public']` → `ObjectCreatedEvent` → flows. DigiD only elevates trust for pages that require it. Do not treat dormant DigiD as blocking anonymous intake.

**How to apply:** If a builder needs "let outsiders submit data," the leaf wiring is: OpenBuild page-designer *configures* an OR FormLink / CaseToken and a Portaliq portal page — a thin toggle that provisions the existing OR + Portaliq primitives, never a public controller/render/write path inside OpenBuild. (2026-07-25: the `public-forms-runtime` change (openbuild PR #8) got this wrong and had to be reconsidered.) Relates to [[integrations-not-leaves]], [[build-means-implement-not-file-issues]], and the OR consume-not-rebuild gates.
