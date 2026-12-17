# ADR-056: Spec Canonical Home, Provenance, and Status Truth

## Status
Proposed

## Date
2026-07-07

## Context

The 2026-07-07 fleet review found a family of documentation-truth failures
that repeatedly sent reviewers (human and agent) chasing wrong conclusions:

1. **Branch-only spec payloads.** financeq holds 21 and purchaseq 13
   `spec/*` branches carrying complete `opsx-ff` output that never merged to
   the default branch. At HEAD both apps show only an IA ADR; the opsx flow
   stalled after `opsx-ff`. The branches use the superseded monolithic
   `specs.md` + `hydra.json` format, and both apps' own ADR-001s reference
   files that don't resolve in the checked-out tree.
2. **Template/provenance leakage.** 7 of financeq's 21 branch proposals are
   titled for a *different app* ("Shillinq") with generic private-sector ERP
   content instead of the gemeente BBV/Iv3 domain — seeded from a shared
   demand corpus with no check that the output names its target app.
3. **Status labels that lie.** scholiq's `course-management` spec says
   `status: done` for a cmi5/xAPI pipeline with no LrsController anywhere;
   planix's time-tracking spec references an implementation change that never
   existed; ADR-044's own "shipped" list names larpingapp/openbuild as
   migrated to `buildManifest` while their `main.js` hand-rolls the pipeline;
   opencatalogi's dashboard spec says "Status: Implemented" over client-side
   count derivation; nldesign's coverage report flags two bugs fixed weeks
   ago; an openconnector retrofit change documents now-dead code as live;
   archived-change checkboxes were found unchecked on shipped work and checked
   on unshipped work.

The shared root cause: prose claims about implementation state are written
once and never mechanically re-verified, and specs can live in places the
tooling never looks.

## Decision

### 1. The default branch is the only canonical spec home
A spec or change exists when it is on the app's default branch in the house
delta format (`openspec/changes/<id>/` with `proposal.md`, `tasks.md`,
`specs/<capability>/spec.md` deltas, `.openspec.yaml`). Content on `spec/*`
branches is *input*, not state: fleet audits MUST NOT count branch existence
as "started", and `opsx-plan-to-issues`/`opsx-apply` only operate on
default-branch changes. Existing branch corpora (financeq, purchaseq — spot-
check planix and scholiq per the same seeding session) get one-time
sync-and-convert changes (financeq's `sync-and-relabel-orphaned-spec-branches`
is the template).

### 2. Provenance gate on generated spec payloads
At `opsx-ff` completion and at sync time, the generated proposal's own
title/summary MUST reference the target app id; any other Conduction app name
in title position fails (cross-app dependency references in the body are
fine). This is financeq's local ADR-002 promoted fleet-wide.

### 3. Status claims require an anchor or a date
- Spec `status:`/"Implemented"/"shipped" annotations and ADR consequence
  adoption lists MUST cite a verifiable anchor (PR number, commit, or an
  `@spec`-tagged symbol) — unanchored claims are treated as aspiration, and
  `opsx-verify` flags them.
- Adoption lists in ADRs (like ADR-044's) are replaced by, or backed with, a
  mechanical check wherever one is feasible (see the
  `add-menu-pipeline-dedup-gate` change accompanying this ADR).
- Generated audit artifacts (coverage reports, feature-counsel reports) carry
  their creation date and are stale once any flagged file has a newer commit;
  tooling that consumes them MUST re-verify against HEAD first.

### 4. Phantom-reference check
Every `changes/<slug>` reference inside `openspec/specs/**` and
`openspec/ROADMAP.md` MUST resolve to an existing active or archived change
(companion of the existing `hydra-gate-spec-anchor-existence`, which covers
the code→spec direction).

## Consequences

- Reviewers and agents can trust HEAD again: if it isn't on the default
  branch with an anchor, it isn't done.
- One-time migration cost for financeq/purchaseq branch corpora; the
  provenance gate makes the mislabeled-content class unrepeatable.
- `opsx-ff`, `opsx-sync`, and `opsx-verify` skills need small updates
  (provenance check, anchor check, phantom-reference check) — tracked as
  hydra changes, not in this ADR.
- Template-scaffold drift (petstore shipping the template's fictitious
  `Article` specs) is the same disease in reverse; the post-scaffold checklist
  gains "replace template openspec content" as a required step.
