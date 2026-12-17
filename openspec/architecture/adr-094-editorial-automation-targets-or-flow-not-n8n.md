# ADR-094: New automation work targets OpenRegister's flow engine, not n8n — starting with the editorial register's source discovery

## Status
Accepted

## Date
2026-08-17

## Context

n8n is live in this fleet on two independent paths, neither of which this
ADR touches:

- **Local dev**: `.github/docker-compose.yml`'s default profile starts
  `db + nextcloud + n8n` (root `apps-extra/CLAUDE.md`, Docker Environment
  section).
- **ExApp sidecar**: `n8n-nextcloud` is listed as one of five ExApp Sidecar
  Wrappers (root `apps-extra/CLAUDE.md`, Conduction Apps section).
- **OpenRegister's external-engine abstraction**: `lib/WorkflowEngine/`
  ships `N8nAdapter.php` and `WindmillAdapter.php` behind
  `WorkflowEngineInterface`, delegating individual flow *steps* to an
  external n8n or Windmill instance. [ADR-065](adr-065-flow-engine-and-canvas.md)
  (2026-07-16, landed 2026-08-04) explicitly left this alone: *"OR's
  n8n/Windmill abstraction (`lib/WorkflowEngine/`) is orthogonal and
  untouched: it delegates to external engines. This ADR governs the
  internal one."*

What ADR-065 *did* settle is where a **new internal automation** belongs:
one flow engine, in OpenRegister, built on `symfony/workflow`, with its own
scheduling primitive. That primitive already exists and already frames
itself explicitly as the n8n-replacement path — `FlowScheduleService.php`'s
own docblock: *"Fires flows that are due on a schedule — n8n's Schedule /
Cron trigger."* — paired with `TriggerScheduleNode` in
`lib/Service/Flow/Nodes/`. This was built for exactly the class of problem
n8n is usually reached for (poll something periodically, act on what
changed) and has sat unused for that purpose.

The concrete trigger for writing this down now: Specter's editorial
register (`concurrentie-analyse`, the blog-source knowledge graph — sources,
concepts, thought lines, blog posts) needs a phase-2 discovery step —
periodically polling RSS feeds / newsletters for new candidate sources and
writing them into `editorial_sources` with `status: inbox`. That is a
scheduled-automation decision point, and reaching for n8n by default (the
running container is right there) would be the path of least resistance and
the wrong one per the direction above.

## Decision

1. **New automation work targets OR's internal FlowEngine (ADR-065), not
   n8n.** Starting concretely with the editorial register's source
   discovery: a scheduled OR flow (`trigger: schedule` + `cron`, via
   `TriggerScheduleNode` / `FlowScheduleService`), not an n8n workflow.
2. **n8n is not retired.** The docker-compose profile, the `n8n-nextcloud`
   ExApp wrapper, and `N8nAdapter` / `WindmillAdapter` keep working for
   whatever already depends on them. This ADR is forward-looking only — it
   governs where *new* automation gets built, not a migration of existing
   n8n workflows.
3. **Known gap, not invented here**: the node registry
   (`lib/Service/Flow/Nodes/`: Explode, Filter, Iterate, Loop, Map, Merge,
   ObjectRead, ObjectWrite, Router, SetFields, Switch, TriggerManual,
   TriggerObject, TriggerSchedule, Wait) has no outbound-HTTP-fetch node
   today. Building or wiring one is a prerequisite for the editorial
   discovery flow and is tracked as follow-up work in the editorial
   register's own change, not solved by this ADR.
4. **Enforcement mirrors ADR-065 §8**: a PR that adds a *new* n8n workflow
   for something the OR flow engine already covers (schedule/cron trigger,
   object read/write, filter/map) is a review flag pointing back to this
   ADR. Modifying an existing n8n workflow already in production is
   unaffected.

## Consequences

**Positive**

- The editorial register's discovery phase gets a home that is already
  RBAC'd, audited, and object-native (OR objects in, OR objects out) instead
  of a second system with its own credentials and its own idea of what an
  "object" is.
- `FlowScheduleService` stops being a built-but-unused capability — this is
  its first real consumer outside the fleet's internal case/status flows.
- One less thing to explain to a new engineer: "when do we reach for n8n
  vs. OR flows" now has a written answer instead of "whichever container is
  already running."

**Negative / costs**

- The missing HTTP-fetch node is a real gap. Until it exists, the discovery
  phase cannot ship — this ADR does not pretend otherwise.
- n8n's mature library of pre-built integration nodes (RSS, email, hundreds
  of SaaS connectors) has no OR-flow equivalent yet. Each new integration
  needs its own OR flow node, which is slower per-integration than n8n's
  point-and-click connector library. Accepted deliberately: fewer, OR-native
  integrations over many n8n-native ones that bypass RBAC/audit.

**Neutral**

- Existing n8n usage (dev docker-compose, `n8n-nextcloud` ExApp) is
  unaffected and un-deprecated by this decision.

## Verification

- `lib/Service/Flow/FlowScheduleService.php` and
  `lib/Service/Flow/Nodes/TriggerScheduleNode.php` exist on this checkout
  (verified 2026-08-17) and are the mechanism decision 1 points at — not
  aspirational.
- The missing HTTP-fetch node claim in decision 3 was checked by listing
  `lib/Service/Flow/Nodes/` directly; no node in that directory performs an
  outbound HTTP request.

## Related

- [ADR-065](adr-065-flow-engine-and-canvas.md) — the flow engine this ADR
  routes new automation to; the "Neutral" section there is what left n8n's
  external-delegation path untouched, which this ADR does not change.
- [ADR-022](adr-022-apps-consume-or-abstractions.md) — the governing rule
  ADR-065 itself is grounded in: apps consume OR abstractions rather than
  growing their own.
- `concurrentie-analyse` editorial register (`intelligence/migrations/0025_editorial_register.py`)
  — the concrete consumer that prompted this decision.
