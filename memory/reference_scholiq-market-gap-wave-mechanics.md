---
name: scholiq-market-gap-wave-mechanics
description: Pipeline gotchas from the 15-change opsx build wave across 4 Codeberg repos (2026-07-12/13)
metadata:
  node_type: memory
  type: reference
  originSessionId: 0f0b25d4-0819-4c06-94ef-4d391d3bf322
  hub: hub_platform
  visibility: public
---

Mechanics/gotchas from the [[scholiq-market-gap-wave-2026-07-12]] wave (opsx-ff → apply → verify → archive across scholiq/openregister/opencatalogi/openconnector).

**openspec validate (v1.2.0) delta parsing:** the parser reads ONLY the FIRST physical line after `### Requirement:` for the MUST/SHALL keyword — if the normative sentence wraps or a citation precedes it, validation fails. Put `The system SHALL/MUST …` on line 1. Debug with `openspec change show <slug> --json --deltas-only`. Empty `specs/<cap>/` dir (no spec.md) = "no deltas found". `## Requirements` header must be `## ADDED/MODIFIED Requirements`.

**openspec archive (`archive <slug> --yes`)** merges delta into canonical `openspec/specs/<cap>/spec.md` and moves the change to `archive/<YYYY-MM-DD>-<slug>/`. It matches a `MODIFIED`/`ADDED` block by EXACT requirement-header string against the canonical. Mismatches abort atomically. Fixes seen:
- MODIFIED for a requirement not yet in canonical → change to ADDED.
- ADDED for one already in canonical (e.g. generic "Frontend is declarative…") → change to MODIFIED.
- Header text changed (e.g. "All 15 schemas"→"All 20 schemas") → add a `## RENAMED Requirements` section with `- FROM: \`### Requirement: <old>\`` / `- TO: \`### Requirement: <new>\``, keep the MODIFIED block under the NEW header. (Used this to reconcile openconnector REQ-A-002 count drift 15→20 — fixing pre-existing debt.)
- Archive same-capability changes in an order so cumulative deltas apply (grading/data-exchange/course-management each touched by 3 scholiq changes).

**Reconcile spec to REALITY before archiving:** if apply pivoted the mechanism (eudi-push spec said ADR-041 events but code shipped REST delegation), the delta spec still asserts the abandoned mechanism — archiving merges a FALSE requirement into canonical. Rewrite the delta spec + add an "Implementation note" to proposal.md before archive. A verify+archive agent that greps for the named deliverables catches this.

**Test infra:** host PHP is 8.2 but scholiq/OR/OC/OCON deps need 8.3 → run PHPUnit in `docker run --rm -v <worktree>:/app -w /app php:8.3-cli ./vendor/bin/phpunit -c phpunit-unit.xml`. Leaf-repo vendor installs need `composer install --ignore-platform-reqs` (composer:2 image). Baselines carry PRE-EXISTING failures (OR 56 err/8 fail, OC 3 err/1 fail, OCON 9 fail — SharePoint/S3/Adapter tests) — brief every apply agent with the exact baseline so "no NEW failures" is the bar. `gate-46 spec-anchor-existence` fails fleet-wide (hundreds of `@spec .../tasks.md#task-N` anchors) — pre-existing, don't chase it.

**Codeberg admin-merge loop (reused ~19x):** branch from development → push → POST pulls → poll `mergeable` → merge `{"Do":"merge","force_merge":true}` (force_merge bypasses status checks since tested locally, NOT conflicts) → ff development. PR-create 504s: retry loop that FIRST checks for an existing PR by head ref before re-POSTing (a 504 can still create it). Space creates ≥25s / pushes ≥75s / unique titles per [[codeberg-pr-api-and-merge-tree-gotchas]]. `land-change.sh` in scratchpad automates it.

**wip-branch merge conflicts** (openconnector LTI vs parallel PSD2/peppol work): register JSON both-added schemas → union-merge by extracting `git show :2:` (ours)/`:3:` (theirs) stages and `jq`-merging `components.schemas` + `components.registers.<reg>.schemas[]` (a new schema needs BOTH or it imports-but-doesn't-attach — the eudi fragment hit this too). routes.php/info.xml both-added → keep both hunks, drop marker lines.

**Isolation:** did ALL work in fresh `git worktree add /home/rubenlinde/scholiq-goal/<app>-dev development` — the main apps-extra checkouts were on `chore/ncvue-beta190` with dirty WIP, left untouched (per [[stale-local-checkouts-fake-wip]]). Apply agents were told NO git (orchestrator lands everything); one agent self-disclosed a stray `git stash`/pop, another a scripted manifest edit — both reverted/verified.

**Session-limit resilience:** two session cutoffs killed mid-wave agents; their FILE work persisted on disk. Recovery = inventory each change dir, dispatch resume agents that read+repair+complete rather than redo. Shared scratchpad briefs (`specwrite-common.md`, `apply-common.md`) got wiped on session switch — agents recovered by mirroring sibling changes; re-create the briefs after a switch.

- A MODIFIED block replaces the canonical requirement wholesale. Archiving with the change's original wording silently restored a superseded requirement over the measured one (dossiq, about 11 Sep 2026).
- A task blocked "waiting on feature X" asserts that X is the only gap. When X ships, re-derive the blockers: of six such tasks, two were unblocked, the rest were blocked for unnamed reasons, and one had been closable before the bump.
