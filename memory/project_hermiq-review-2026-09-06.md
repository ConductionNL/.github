---
name: hermiq-review-2026-09-06
description: The hermiq completeness/abstraction/usefulness review of 2026-09-06, what it fixed (PR 772, merged), and the eight findings recorded but deliberately not fixed.
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Reviewed hermiq for completeness, abstraction and usefulness on 2026-09-06.
**PR #772 merged to `development` as `fab258bd`** (10 commits, 213 files).

## Fixed, all verified

1. **The agent edit form discarded input** typed before its self-fetch landed →
   [[a-form-that-renders-before-its-fetch-lands-discards-what-you-type]]
2. **Two dead links** to `/apps/hermiq/schedules/<uuid>`, a route the manifest never
   declared. `DeliveryService` builds the link on EVERY Talk delivery and failure alert.
3. **801 KB of CSS shipped as JS to every page** →
   [[style-loader-inlines-a-stylesheet-into-an-always-loaded-script]]
4. **The budget check was never in `frontend-checks`** →
   [[a-check-not-listed-in-frontend-checks-runs-nowhere]]
5. **No cross-agent run list**; flow-triggered runs were invisible to every listing while
   the dashboard counted them. New `GET /api/runs` + Runs page.
6. **The openspec board**: 71 active → 38. 29 done-and-unarchived, 4 shipped-but-unticked,
   10 capabilities given a baseline spec they never had.

Plus `docs/features/` (19 pages, did not exist), Dutch l10n, and contract tests.

## NOT fixed, recorded deliberately

- **The Session chain is blocked by its own gate 1.2**: slug `session` resolves to
  scholiq's schema (id 336). Hermiq's own is `agentsession` (id 1154) — this register
  prefixes to dodge collisions (`agentskill`, `agentbudget`, `agentwebhook`). The
  migration's stated 282 objects were **1** on the dev instance, so its per-object
  safety check cannot run. Ruben asked for the whole chain; I stopped and said why.
- `Agent` is a 41-property god-object across seven concerns. Breaking to change.
- `AiFeature` mixes Dutch and English field names (`doel`, `dataBronnen` vs
  `statutoryBasis`, `humanIntervention`). Stored data.
- `lib/Service/` holds 2 exception classes and a DTO among 68 services.
- Nav is inconsistent: MCP tools in main, Guardrail policy and Tenant ops in settings;
  Flows under settings despite being the richest surface.
- 40 of 58 specs still have no feature doc.
- ~475 spec scenarios carry no `@e2e` tag (gate-19 advisory, 545 at CI scope).
- Talk room-ownership e2e skips everywhere: `spreed` is installed but not enabled on the
  dev instance and absent in CI, so that behaviour has NO automated coverage at all.

## Corrections I had to make mid-review

I told Ruben the agent detail page shows 9 of 41 fields *because* the `agent` slug
resolves to buildiq's schema. Wrong framing: the global `/api/schemas/agent` collision is
real, but hermiq's agent schema is correctly registered in its own register with all 41
properties, and the widget shows 9 because its `include` list names 9.
