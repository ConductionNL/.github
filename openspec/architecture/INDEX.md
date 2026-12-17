# Company ADRs: index

One line per architecture decision of the Conduction fleet. Read this before changing any app; open the ADR itself for anything the line touches. Each app repo keeps its own ADRs in its `openspec/architecture/`; read those too.

| ADR | Decision | Main rule |
|---|---|---|
| [001](adr-001-data-layer.md) | Data layer | ALL domain data → OpenRegister objects. NO custom Entity/Mapper for domain data. |
| [002](adr-002-api.md) | Api | URL pattern: `/index.php/apps/{app}/api/{resource}` — lowercase plural, hyphens. |
| [003](adr-003-backend.md) | Backend | **Controller → Service → Mapper** (strict 3-layer). Controllers NEVER call mappers directly. |
| [004](adr-004-frontend.md) | Frontend | **Vue 2 + Pinia + @nextcloud/vue + @conduction/nextcloud-vue**. NO Vuex. Options API only. |
| [005](adr-005-security.md) | Security | Auth: Nextcloud built-in ONLY. NO custom login, sessions, tokens, password storage. |
| [006](adr-006-metrics.md) | Metrics | Every app: `GET /api/metrics` (Prometheus text, admin auth) + `GET /api/health` (JSON, public). |
| [007](adr-007-i18n.md) | Internationalization (i18n) | Accepted |
| [008](adr-008-testing.md) | Testing | Every new PHP service/controller → PHPUnit tests in `tests/Unit/` (≥3 methods). |
| [009](adr-009-docs.md) | Docs | Every user-facing feature → docs in `docs/` with screenshots from running app. |
| [010](adr-010-nl-design.md) | Nl design | ALL UI: CSS custom properties from NL Design System tokens. NO hardcoded colors, fonts, spacing. |
| [011](adr-011-schema-standards.md) | Schema standards | schema.org types/properties as primary vocabulary (`schema:Person`, `schema:Organization`, `schema:Event`). |
| [012](adr-012-deduplication.md) | Deduplication | Before proposing new capability: search OpenRegister specs + services for overlap. Reference + justify if similar exists. |
| [013](adr-013-container-pool.md) | Unified Container Pool | Accepted |
| [014](adr-014-licensing.md) | Licensing | Licence: EUPL-1.2 (European Union Public Licence). |
| [015](adr-015-common-patterns.md) | Common patterns | Common Conduction patterns. These apply to ALL apps. Every item below was found 3+ times |
| [016](adr-016-routes.md) | Routes | Routes: `appinfo/routes.php` is the ONLY registration path. NO runtime-registered routes, NO route |
| [017](adr-017-component-composition.md) | Component Composition Rules | Accepted |
| [018](adr-018-features-roadmap-menu.md) | Features & Roadmap Menu | Proposed |
| [019](adr-019-integration-registry.md) | Integration Registry Pattern | Accepted |
| [020](adr-020-gate-scope-to-pr-diff.md) | — Mechanical gates are scoped to the PR diff, not the whole repo | Accepted |
| [021](adr-021-bounded-fix-scope-by-shape.md) | Reviewer bounded-fix scope is defined by change shape, not line count | Accepted |
| [022](adr-022-apps-consume-or-abstractions.md) | Apps Consume OpenRegister Abstractions | Accepted |
| [023](adr-023-action-authorization.md) | Action-level authorization via admin-configured action/group mappings | Accepted |
| [024](adr-024-app-manifest.md) | App Manifest (fleet-wide adoption) | Accepted (2026-05-10 — decidesk + softwarecatalog + zaakafhandelapp + procest + pipelinq live; opencatalogi awaiting review) |
| [025](adr-025-i18n-source-of-truth.md) | i18n source-of-truth and API language negotiation | Proposed |
| [026](adr-026-store-migration-patterns.md) | Store Migration Patterns (consumer apps onto `createObjectStore`) | Accepted |
| [029](adr-029-route-reachability-gate.md) | Mechanical gate for controller-route reachability | Accepted |
| [030](adr-030-journeydoc-pattern.md) | Journeydoc — capture-driven user documentation | Accepted |
| [031](adr-031-schema-declarative-business-logic.md) | Schema-declarative business logic over service classes | Proposed |
| [032](adr-032-spec-sizing-and-chaining.md) | Spec sizing taxonomy and chained-spec routing | Proposed |
| [033](adr-033-collaborative-editing.md) | Collaborative Editing Pattern | Proposed |
| [034](adr-034-ai-chat-companion.md) | AI Chat Companion — Cross-App Architecture | Proposed (amended 2026-07-05) |
| [035](adr-035-mcp-per-app-coverage.md) | MCP per-app coverage is a fleet expectation | Proposed (amended 2026-07-05) |
| [036](adr-036-universal-widget-manifest.md) | Universal Widget Manifest (v2) | Proposed |
| [037](adr-037-modular-config-fragments.md) | Modular register & manifest fragments for conflict-free concurrent builds | > **Keeps ADR-037; a second document shared this number until 2026-08-26.** |
| [038](adr-038-canonical-req-id-format.md) | Canonical Requirement Heading Format | > **Renumbered ADR-037 → ADR-038 on 2026-08-26.** `ADR-037` was claimed by two |
| [039](adr-039-root-config-consolidation.md) | Root Configuration Consolidation | Accepted (2026-05-21 — fleet-wide rollout completed across 17 PHP apps via template + per-app PRs) |
| [040](adr-040-apphost-declarative-observability-and-boilerplate-offload.md) | AppHost — Declarative Observability + Boilerplate Offload | Proposed |
| [041](adr-041-cross-app-commands-via-events.md) | Cross-App Commands via Events; the Integration-Registry / Reference-Provider Boundary | > **Keeps ADR-041; a second document shared this number until 2026-08-26.** |
| [042](adr-042-first-time-setup-wizard.md) | App First-Time Setup Wizard | Proposed |
| [043](adr-043-product-walkthrough-engine.md) | Abstract Product Walkthrough Engine | Proposed |
| [044](adr-044-menu-architecture.md) | Menu architecture — shared buildManifest pipeline, settings-foldout, and cards-collapse | Proposed |
| [045](adr-045-openregister-owns-mdm-surface.md) | OpenRegister Owns the MDM / Data-Governance Surface | Proposed |
| [046](adr-046-portal-contribution-contract.md) | The Portal Contribution Contract | Accepted (retro-documented) |
| [047](adr-047-openregister-owns-avg-dsar-workflow.md) | OpenRegister Owns the AVG/DSAR Case-Management Workflow | Proposed |
| [048](adr-048-cross-app-semantic-references.md) | Cross-app object references resolve by canonical semantic type | Proposed |
| [049](adr-049-declarative-widget-vocabulary.md) | Declarative Widget Vocabulary (extends ADR-036) | > **Keeps ADR-049; two other documents shared this number until 2026-08-26.** |
| [050](adr-050-response-envelope.md) | — JSON response envelope conventions | > **Keeps ADR-050; a second document shared this number until 2026-08-26.** |
| [051](adr-051-semantic-object-handoff.md) | Cross-app workflows hand off via canonical semantic primitives | > **Keeps ADR-051; a second document shared this number until 2026-08-26.** |
| [052](adr-052-url-canonicalization.md) | — URL comparison uses a shared canonicalizer utility | Accepted |
| [053](adr-053-semantic-color-tokens.md) | Semantic Color Tokens for Manifests, Widgets, and Charts | Proposed |
| [054](adr-054-public-surface-hardening.md) | Public Surface Hardening — Rate Limits, CSRF on Writes, Webhook Secrets, Token Signing | Proposed |
| [055](adr-055-authorization-gate-extensions.md) | Authorization Gate Extensions — Create-Time Actors, Write Symmetry, Tenant Scope, RBAC Bypass Flags | Proposed |
| [056](adr-056-spec-canonical-home-and-status-truth.md) | Spec Canonical Home, Provenance, and Status Truth | Proposed |
| [057](adr-057-i18n-locale-parity-and-key-hygiene.md) | i18n Locale Parity and Key Hygiene | Proposed |
| [058](adr-058-bounded-object-queries.md) | Bounded Object Queries (OpenRegister findAll/searchObjects) | Proposed |
| [059](adr-059-keyboard-operability-custom-controls.md) | Keyboard Operability for Custom Interactive Controls | Proposed |
| [060](adr-060-test-reality-and-phantom-green.md) | Test Reality — Closing the Phantom-Green Gaps | Proposed |
| [061](adr-061-frontend-bundle-and-boot-hygiene.md) | Frontend Bundle and Boot Hygiene | Proposed |
| [062](adr-062-detail-page-grid-discipline.md) | Detail-Page Grid Discipline — the Cell Is the Budget | Proposed (rev 4 — rule 2 now mandates one widget per KPI on detail pages, |
| [063](adr-063-mcp-platform-abstraction.md) | MCP is a platform abstraction — schema-declared tools, OR-derived, Hermiq-consumed | Proposed (2026-07-12) |
| [064](adr-064-credential-custody.md) | Secrets live in Doriath — apps store a `credentialRef`, never a secret | Proposed (2026-07-16) |
| [065](adr-065-flow-engine-and-canvas.md) | One flow engine in OpenRegister, one canvas in nc-vue — the word "flow" stops meaning five things | Accepted — partially implemented. See **Status on landing (2026-08-04)** below |
| [066](adr-066-cross-app-leaf-registration.md) | Narrow lifting of the ADR-041 moratorium — sibling apps may contribute leaf providers via a typed collect-event (render-and-read only) | Accepted |
| [067](adr-067-shared-egress-plane.md) | External HTTP Egress Is a Shared Plane (OpenConnector + One Egress Guard) | Proposed |
| [068](adr-068-skill-maturity-and-self-learning.md) | Skill Maturity Levels (L1–L7) and Self-Learning Skills | Proposed |
| [069](adr-069-background-job-and-repair-conventions.md) | Background-Job, Repair-Step, and Listener Conventions | Proposed |
| [070](adr-070-or-backed-persistence-default.md) | OpenRegister-Backed Persistence Is the Default; Opting Out Requires an Exception ADR | Proposed |
| [071](adr-071-shared-frontend-runtime.md) | The Shared Frontend Runtime Lives in @conduction/nextcloud-vue | Proposed |
| [072](adr-072-ncvue-component-absorption.md) | Component Absorption Pipeline — Hand-Rolled in Two Apps Means It Moves to nc-vue | Proposed |
| [073](adr-073-vue3-ncvue-target.md) | The Vue 3 nc-vue Line (v2.x) Is the Fleet Target; Beta Pins Must Not Drift | Proposed |
| [074](adr-074-e2e-surface-coverage-baseline.md) | Full-Surface Playwright Coverage Baseline (and the Ban on Green-but-Dead Specs) | Proposed |
| [075](adr-075-document-generation-one-channel.md) | Document/PDF Generation Has One Owner and One Channel | Proposed |
| [076](adr-076-apphost-settings-plane.md) | App Scaffold and Settings Plane Are AppHost Services | > **Keeps ADR-076; a second document shared this number until 2026-08-26.** |
| [077](adr-077-semantic-icon-vocabulary.md) | Semantic Icon Vocabulary — one icon per concept, fleet-wide | Proposed |
| [078](adr-078-object-event-work-placement.md) | Post-Event Listener Work Is Asynchronous to the Write | **Status**: Proposed |
| [079](adr-079-settings-surface-placement.md) | Settings Surface Placement — admin config in the NC settings framework, the gear is per-user | Proposed |
| [080](adr-080-store-plane.md) | The Store Plane — OpenRegister owns discovery, the app owns install | Proposed |
| [081](adr-081-vue3-migration.md) | Adopt Vue 3 across the fleet — the shared library moves first, or nothing moves | > **Keeps ADR-081; two other documents shared this number until 2026-08-26.** |
| [082](adr-082-public-endpoint-throttling.md) | Every Public Endpoint Is Throttled — And the Attribute Alone Does Nothing | Proposed |
| [083](adr-083-openregister-dependency-shape.md) | OpenRegister Is a Constructor-Injected, Runtime-Guarded Dependency | Proposed |
| [084](adr-084-openregister-published-contract.md) | OpenRegister Publishes Its Consumed Surface as an Interface | > **Keeps ADR-084; a second document shared this number until 2026-08-26.** |
| [085](adr-085-forms-and-journeys.md) | Forms and Journeys Are OpenRegister Data, Rendered by One Runtime in Three Hosts | Proposed |
| [086](adr-086-portaliq-headless-cms.md) | Portaliq Is the Fleet's Headless CMS | Proposed |
| [087](adr-087-office-suite-abstraction.md) | Office-Suite Divergence Is Brokered, Not Driven | Proposed |
| [088](adr-088-agent-authored-artefacts-are-marked.md) | Agent-Authored Artefacts Are Marked and Recorded | Proposed |
| [089](adr-089-communal-core-loads-once.md) | The Communal Core Is Shrunk Before It Is Shared | Proposed |
| [090](adr-090-dependency-integrity-gates.md) | A Build May Not Start From A Tree That Disagrees With Its Lockfile | Proposed |
| [091](adr-091-external-api-surface-belongs-to-openconnector.md) | Externally-Authenticated API Surface Belongs to OpenConnector | Proposed |
| [092](adr-092-openconnector-dialect-retirement.md) | Retire the classic OpenConnector ingestion dialect in favour of OpenRegister's Flow engine | Proposed |
| [093](adr-093-composer-dependency-cooldown.md) | Composer Dependencies Get A Cooldown Too, Via Dependabot | Proposed |
| [094](adr-094-editorial-automation-targets-or-flow-not-n8n.md) | New automation work targets OpenRegister's flow engine, not n8n — starting with the editorial register's source discovery | Accepted |
| [095](adr-095-tool-grants-are-a-structure-not-a-string.md) | An agent's tool grants are a structure, not a list of strings | Accepted — supersedes the `string[]` half of [ADR-035](adr-035-mcp-per-app-coverage.md) Decision 4. |
| [096](adr-096-dashboard-landing-index-detail-norm.md) | Dashboards are the app landing page; every other collection surface is a CnIndexPage index leading to a detail page | Accepted |
| [097](adr-097-navigation-budget.md) | Navigation Budget — four domains, six at the ceiling, and what does not count against them | Proposed |
| [098](adr-098-fleet-workflow-convergence.md) | The fleet converges on the OR engine for all workflows — and a node can be a person, a group, or an agent | Proposed — extends [ADR-065](adr-065-flow-engine-and-canvas.md) (which named human tasks "an explicit gap the fleet owns", Decision 3) without altering any of its deci... |
| [099](adr-099-acting-on-behalf-of-a-user.md) | Acting on behalf of a user is a granted, run-scoped identity | Accepted. |
| [100](adr-100-a-well-formed-app.md) | A well-formed app — identity, repository root, `lib/` vocabulary, and the custom-page ratchet | Proposed |
| [101](adr-101-universal-in-app-editing.md) | Universal In-App Editing via OpenBuild | > **Renumbered ADR-041 → ADR-101 on 2026-08-26.** `ADR-041` was claimed by two |
| [102](adr-102-config-fail-mode.md) | — Security-relevant config keys must declare a fail-mode | > **Renumbered ADR-049 → ADR-102 on 2026-08-26.** `ADR-049` was claimed by two |
| [103](adr-103-virtual-schemas-and-nc-entity-semantic-providers.md) | Nextcloud entities as virtual schemas + inheritance-aware semantic providers | > **Renumbered ADR-049 → ADR-103 on 2026-08-26.** `ADR-049` was claimed by two |
| [105](adr-105-controller-exception-translation.md) | — Controller methods handle service `@throws` — translate to `JSONResponse` or re-declare | > **Renumbered ADR-051 → ADR-105 on 2026-08-26.** `ADR-051` was claimed by two |
| [106](adr-106-request-lifecycle-work-placement.md) | Setup Work Belongs to Install, Upgrade or Cron — Never to a Request | > **Renumbered ADR-076 → ADR-106 on 2026-08-26.** `ADR-076` was claimed by two |
| [107](adr-107-money-and-effort-ownership.md) | Money and effort have one home each — Shillinq books, Pipelinq charges, Hrmq costs labour, domain apps only classify | > **Renumbered ADR-081 → ADR-107 on 2026-08-26.** `ADR-081` was claimed by two |
| [108](adr-108-public-surface-placement.md) | Public Surface Placement — Citizen-Facing Object Access Belongs to Portaliq | > **Renumbered ADR-081 → ADR-108 on 2026-08-26.** `ADR-081` was claimed by two |
| [109](adr-109-public-portal-shared-runtime.md) | The Public Portal Runs the Shared Manifest Runtime | > **Renumbered ADR-084 → ADR-109 on 2026-08-26.** `ADR-084` was claimed by two |
| [110](adr-110-app-navigation-contract.md) | A link that leaves the app leaves the navigation — Integrations, and Flows as a real page | Proposed — refines [ADR-044](adr-044-menu-architecture.md) (menu architecture) with a fourth section and a placement rule, and amends [ADR-047](adr-047-openregister-ow... |
| [111](adr-111-demo-data-and-setup-walkthrough.md) | Every app ships demo data for every schema, offered first in a setup walkthrough | *Status**: proposed |
| [112](adr-112-reports-are-one-page.md) | Reports are one page of cards, in the footer, in every app | Proposed — refines [ADR-044](adr-044-menu-architecture.md) (menu architecture) |
| [113](adr-113-cross-app-widgets-declare-their-app.md) | A widget that leans on another app says so, and never renders a number instead | Proposed — refines [ADR-062](adr-062-detail-page-grid-discipline.md) (detail-page |
| [114](adr-114-app-chrome-is-seven-items.md) | The app chrome is seven items, and one gate says so | Proposed. Consolidates the placement half of [ADR-044](adr-044-menu-architecture.md), and **amends** [ADR-018](adr-018-features-roadmap-menu.md) (lifts its gate morato... |
| [115](adr-115-a-green-instrument-is-not-a-present-feature.md) | A green instrument is not a present feature | Proposed. Neighbour to [ADR-113](adr-113-cross-app-widgets-declare-their-app.md), which covers a read that fails and renders a plausible number. This one covers a chec... |
| [141](adr-141-app-workflows-three-thin-callers.md) | App workflows are three thin callers plus one central orchestrator, synced from one canonical set | Proposed. Numbered after hydra's highest ADR (ADR-140, 14 Dec 2026), so the citation key stays unique across the fleet (gate 95). Builds on [ADR-122](https://github.co... |
| [142](adr-142-ci-matrix-small-on-main-full-towards-release.md) | The PHPUnit matrix is small on main and full towards release | Proposed. Numbered after ADR-141 (14 Dec 2026), so the citation key stays unique across the fleet (gate 95). Builds on ADR-141, whose `ci.yml` caller triggers on `main... |
| [144](adr-144-draft-prs-run-no-ci.md) | Draft pull requests run no CI | Proposed. Numbered after ADR-143 (in flight on feature/ci-pr-light), so the citation key stays unique across the fleet (gate 95). Extends ADR-141 (the thin caller temp... |
| [145](adr-145-heavy-checks-run-towards-releases.md) | Heavy checks run towards releases | Proposed. Extends ADR-142 (small matrix on main, full matrix towards release) and ADR-144 (draft pull requests run no CI). |
