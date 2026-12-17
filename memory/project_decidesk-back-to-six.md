---
name: decidesk-back-to-six
description: "Decidesk IA + domain-model refactor programme (2026-08-19) — collapse 44-entry nav to 6 clusters, model unification, boundary moves; executed via sonnet FF subagents + opsx, judged by main agent"
metadata:
  node_type: memory
  type: project
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-20T09:20:28.937Z
  hub: hub_programmes
  visibility: public
---

# Decidesk "Back to Six" refactor programme (started 2026-08-19)

Plan artifact: https://claude.ai/code/artifact/d1cc6c7a-c67d-4298-a1e0-fee12d3ab51e

**Root cause:** base manifest has 7 menu items; 22 `src/manifest.d/*.json` fragments self-inject 35 top-level entries → 44-entry flat nav, violating decidesk's own ADR-004 (hard 6-item ceiling). `src/menu-layout.json` (the placement tool) was EMPTY. Cycle 1 (June 2026: ia-six-item-nav, unify-decision-supertype, retire-board-portal, popolo-decision-makers) achieved the six; fragments 45–65 eroded it — no mechanical gate existed.

**Decided target nav:** 1 Dashboard · 2 Meetings · 3 Decisions · 4 **Tasks & Commitments** · 5 Organisation · 6 Registers. Gear = config items. Facet rows removed (pages stay routable).

**Product decisions (Ruben, 2026-08-19):**
- Registers use the manifest system's OWN index/detail pages (NOT OpenRegister generic UI); detail pages optimised for register context.
- Onboarding/offboarding moves COMPLETELY to **hrmq** (⚠️ hrmq is the HR app, NOT hermiq — hermiq = AI-agent scheduler).
- Termijnagenda reframed as **organisation goals** (ISO 9001 §6.2): new `goal` schema — horizon multi-year/annual/quarterly, owner→Person, body→GovernanceBody (bodyType covers departments+commissions), deadline, measurable target, parentGoal cascade; Toezegging/ActionItem/TermijnagendaItem get `goal` refs.
- Nominations = `Decision.decisionType=appointment` (reserved in ADR-005, never implemented) — 1+ Persons for 1+ Posts, materialises Membership on adoption; Voordracht stops being a parallel register.
- ORI: removed from procest entirely; decidesk owns configuration, **openconnector leaf serves the public API** (OriController's #[PublicPage] endpoints + serializers migrate); retire orphaned openregister ORI mock register.

**Overlap verdicts:** no AVG overlap (OR owns verwerkingsregister per ADR-047; decidesk's Geheimhouding = Gemeentewet axis, keep; propose OR confidentiality-tier-with-timed-release primitive). WooCategorieMapping → opencatalogi. Nevenfuncties/gifts STAY (hrmq scoped integrity out). Pending decidesk change `notubiz-ibabs-griffie-koppeling` proposes adapters openconnector ALREADY shipped — reconcile, don't build. 17 workflow/auth classes in lib/Service/ = biggest ADR-022 violation → OR lifecycle/RBAC long-tail.

**Execution model (Ruben's instruction):** sonnet subagents run opsx-ff artifact generation + validation → main agent judges/edits specs → sonnet subagents apply, test (opsx-verify), archive. Waves of ≤4 agents (env cap). Subagents do NO git ops (no branch switch/commit/PR — write openspec/ artifacts only); main agent commits after judging. Decidesk is its own git repo; base branch = development.

**PR #711 ✅ MERGED to development 2026-08-19 16:15Z, 71/71 checks green incl. 2× Playwright e2e** — carried wave 1 + decision-facet widgets + four gate fixes (gate-46 spec anchor after scenario rename; gate-53 ADR-044: removals emptied — UrgentDecisions+Zienswijzen nest under Decisions, MyDeclarations→gear, FeaturesRoadmap→footer, because a removal that orphans a live route is functionality loss; gate-55 widget icons must be in nc-vue's CnWidgetGrid/widgetIcons.js vocabulary; gate-60 every manifest icon must be registered in src/icons.js) + the mode-relabel e2e fix (modeLabels.js keys on the MANIFEST LABEL — renaming a menu label silently bypasses mode relabeling until the map is rekeyed). Overnight goal (Ruben): everything merged to development via admin merge, all debt done, e2e green.

**Wave 1 ✅ SHIPPED 2026-08-19 — PR #711 (decidesk, base development, branch refactor/back-to-six):** ia-six-clusters (nav 44→6, live-verified), nav-ceiling-gate (CI gate, positive control, green 6/0), organisation-goals (goal schema + refs + 5 seeds), appointment-decision-type-schema+membership (Voordracht folded; Membership materialisation on enact live-proven). All five verified by independent agents (0 defects) and archived with spec syncs; app-navigation + organisation-goals specs = done. Gear: NC shell "Personal settings" is NOT suppressible → decidesk entry relabelled "Preferences". phpmd ExcessiveClassComplexity 50→55 w/ rationale. Full flow worked: sonnet FF → judge (caught REQ-numbering collision, Voordrachten placement, Goals forward-declaration) → sonnet apply → 4 verify agents → docs+archive agent → PR.
**Planned wave 2:** meeting/decision/organisation facet composition + register-detail-optimisation. **Wave 3:** unified-decision-templates, consultation-discriminator, model-debt-cleanup (declare undeclared Decision.meeting/agendaItem joins!, Participant shim retirement, BoardProxy+ConflictOfInterest merges, slug fixes), ux-debt-rendering. **Wave 4 (cross-repo):** hrmq onboarding intake, opencatalogi woo-mapping, openconnector ORI serving + procest ori-removal completion + OR mock retirement, OR confidentiality primitive proposal.

Related: [[an-undeclared-field-is-invisible]] (live in Decision↔Meeting join), [[shared-checkout-branch-switched-under-me]], [[parallel-agent-worktrees]].

## ✅ COMPLETE 2026-08-20 — merged to development

**PR #711** (wave 1) and **PR #722** (waves 2+3) both merged on fully green
CI — #722 settled at **71/71 checks, 0 fail**, including the Playwright e2e
leg (132 passed) and all 60 applicable hydra gates.

Nine changes applied, verified by independent agents, and archived:
ia-six-clusters · nav-ceiling-gate · organisation-goals ·
appointment-decision-type-{schema,membership} · meeting/decision/
organisation-facet-composition · register-detail-optimisation ·
unified-decision-templates · consultation-discriminator ·
model-debt-cleanup-{schema,code} · ux-debt-rendering.

**Cross-repo proposals opened as PRs (NOT merged — need their owners):**
openconnector#1302 (ori-public-serving) · openregister#2600
(aggregation-dialect-repair) · openregister#2601
(confidentiality-classification-primitive) · opencatalogi#914
(woo-category-mapping-intake). Upstream bug: nextcloud-vue#703.

**Open decision for Ruben:** the COI IDOR
([[conflict-of-interest-endpoints-are-idor-and-gate7-passed]]) — needs the
authorization rule decided before it can be fixed.

## ✅ Security wave — MERGED 2026-08-20 08:21Z (decidesk#741, 65/65 gates)

Gate-7's blind spot fixed upstream and merged: **ConductionNL/.github#516**
(`8ce91e0de`). Two unsound clears — (1) a DELEGATED authentication helper
(`requireUserOr401()`) cleared a method on its NAME alone, past `#365`'s
inline fix; (2) the OR-RBAC clear was ASSUMED, though it only holds when the
schema declares an `authorization` block. Fleet impact measured BEFORE
merging: **decidesk was the only affected app** (17 others 0→0), with a probe
through the same invocation as the control.

**16 IDORs closed.** Worst: `EIDASSignature::finalize` (any authenticated user
could set version=signed/QES/archive-hash on ANY Minutes uuid);
`Integration::subscribe` (overwrote the single `outcomeCallbackUrl` scalar =
envelope hijack + denial); `BoardEvaluation::publish` (swallowed OR's refusal
and answered **HTTP 200**, so denial ≡ success); `Engagement::index` (every
participant's speech log for any meeting uuid). Three participation intake
endpoints were deliberately LEFT OPEN with spec+register evidence — a real
fail-open turned up there anyway (advisory-vote window guard nested inside an
`if`, so an unresolvable round accepted votes past deadline on a 201).

🔴🔥**`list` IS NOT AN OR ACTION** → [[list-is-not-an-openregister-action]] —
my schema blocks took `decision` out of a fresh instance and killed the e2e
SEED + Newman, on an HTTP 200 "imported successfully".
🔴🔥**"public" in a baseline ≠ anonymous access** →
[[register-baseline-public-is-not-anonymous-access]] — I asserted
unauthenticated exposure in a commit message and PR body before probing it;
withdrawn and corrected on the PR.

**Still open:** (a) a SECOND gate-7 blind spot — an unrelated 403 anywhere in
the body (e.g. anti-SSRF) clears the method, which is why `subscribe()` was
invisible while its identical sibling `getOutcome()` was reported; a candidate
fix false-positived on DELEGATED authorization (403 from
`catch (NotAuthorizedException)`) and was not shipped. (b) `board-evaluation`
grants `read` to `authenticated` instance-wide. (c) 108 files carry
pre-existing SPDX-header inline-comment WARNINGS (0 errors; phpcs CI counts
errors only).


## Moved from the index

Relocated from MEMORY.md 2026-08-20. Same claims, same links.

- onboarding→**hrmq (NOT hermiq!)** · subagents NO git ops.
- 🔴🔥**SEEDED `$ref`s ARE SLUGS** → [slug-refs](reference_seeded-refs-are-slugs-so-uuid-filters-render-empty.md) · **A DEFERRED REGISTER IMPORT INVALIDATES EVERY E2E** → [deferred-import](reference_deferred-register-import-invalidates-every-e2e.md), 🔑**ask the API for `total` first.**
- 🔴**PEER-LINKED TOOLS CANNOT BE BUMPED ONE AT A TIME** → [coupled-bumps](reference_peer-linked-tool-families-must-be-bumped-together.md); stylelint exit 78 = ZERO files linted. ⚠️**phpcs exit 3 is a BITMASK.**
- 🔴**OR PERF: create = 301 queries** → [or-create-301](reference_or-object-create-runs-301-queries.md) · **facets = 1 query/widget** → [facet-queries](reference_facet-composition-multiplies-page-queries.md) · **agg dialect DISCARDED** → [or-agg](reference_or-aggregation-dialect-silently-discarded.md).
