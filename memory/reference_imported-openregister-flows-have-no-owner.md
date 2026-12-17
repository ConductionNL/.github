---
name: imported-openregister-flows-have-no-owner
description: "Flows that arrive through an app's config import have no owner, so OpenRegister refuses to run them; before #4441 that refusal surfaced as an HTML 500 on Run now, and no screen offered the existing adopt endpoint"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Found 2026-10-07 while checking the new flow overview page (OpenRegister #4439, `/flows/{id}/overview`, and run page `/flow-runs/{uuid}`, which used to redirect to the editor): "Run now" returned 500 on every pipelinq flow. Every flow imported from an app's shipped config has no owner, and the run endpoint refuses ownerless flows; the controller let that exception escape as an HTML 500, so the UI said only "That did not work". It blocked Run now in the canvas editor too.

OpenRegister #4441: the refusal now returns its reason ("This flow has no owner, so it cannot run. Adopt it first.") and the overview shows an Adopt button for ownerless flows (the adopt endpoint already existed). Upgrade logs also warn about "shipped flows arriving without an owner"; that is expected, not an error.

Flow data worth knowing for UI work: the API has `lastRunStatus`/`lastRunAt`, versions (`/versions`), per-step duration/input/output, retry and resume; a run has no own start/end/duration (derive from steps) and no stop endpoint; `/api/flow-tasks` has no flow filter.

Related: [[or-system-operation-context]]
