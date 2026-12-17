---
name: badges-filter-event-push-so-a-sweep-is-invisible
description: "Every app-health badge filters event=push, so workflow_dispatch runs (the Friday drift sweep) cannot turn any badge red — dispatching is not reporting."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-19T07:15:06.735Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

**A SCHEDULED RE-RUN THAT NOBODY CAN SEE IS NOT A CHECK.** Measured 2026-08-19.

Every badge on `docs.conduction.nl/hydra/operations/app-health/` carries
`&event=push`:

```
…/code-quality.yml?branch=development&event=push&label=development
```

The fleet drift sweep (`.github/workflows/fleet-drift-sweep.yml`) produces
**`workflow_dispatch`** runs. shields.io therefore does not look at them at
all — the badge keeps showing the last *push* verdict. An app can fail every
gate in the Friday sweep and the fleet page stays green.

🔑 **Positive control, because "the filter looks inert" is the easy mistake.**
On pipelinq/development the two queries genuinely disagree:

| query | newest run it sees |
| --- | --- |
| `?branch=development&event=push` | `push` — success |
| `?branch=development` | `pull_request` — **failure** |

**Dropping the filter is NOT the fix.** Unfiltered, the newest run on a branch
is often a `pull_request` run of a PR merge ref — a verdict about a *proposal*,
not about the branch.

**An `event=workflow_dispatch` badge column IS viable**: an app with zero
dispatch runs renders a grey `no status`, not a false red (verified against
`nextcloud-app-template`). But it must wait until after the first sweep —
every app already carries unrelated *manual* dispatch runs (openregister's
newest was 2026-08-11, failed), so the column would open showing week-old
verdicts as though they were this Friday's.

Fix shipped: a `collect` job that waits for the runs *this* sweep started
(identified by a timestamp stamped before the first dispatch — `gh workflow
run` returns no run id, so "the newest dispatch run" would adopt one from last
week) and **fails** when any app is not `success`. `cancelled`, `no run
appeared` and `still running at deadline` are each red — see
[[cancelled-is-not-failed-and-red-bases]].

⚠️ **Two measurement traps hit while establishing this**, both from
[[an-expression-of-a-pattern-matches-the-pattern]]'s family:

1. **`gh` reads the DEFAULT branch when no `?ref=` is given.** A survey of
   which apps declare `workflow_dispatch` read `main` on the 10 apps that
   default to it and reported 2 apps unreachable. At `?ref=development` all 21
   declare both `workflow_dispatch:` and `push:`. **Name the ref you measured.**
2. **The snap `gh` prints a stderr warning that interleaves with `echo -n`
   labels**, so a value landed under the wrong label and I read openregister as
   having 0 dispatch runs when it has 15. **One clean line per subject; never
   `echo -n` a label before a command that may write to stderr.**

Also: `hermiq` and `hrmq` are **two different live apps** — hermiq is the
AI/flows app (id `hermiq`, 215 lib files), hrmq is HR/payroll (id `hrmq`, 169
lib files). `fleet-apps.json` correctly lists both.

Blocked on the user: an org-level `FLEET_DISPATCH_TOKEN` with `actions: write`
on every repo in `fleet-apps.json`. `GITHUB_TOKEN` is repository-scoped and
cannot dispatch elsewhere; the workflow asserts the token first and exits 1
rather than dispatching nothing and reporting a green sweep.
