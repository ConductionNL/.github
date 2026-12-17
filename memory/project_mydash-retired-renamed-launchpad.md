---
name: mydash-retired-renamed-launchpad
description: mydash is retired — the app is called launchpad everywhere; the mydash repo is archived
metadata:
  node_type: memory
  type: project
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T05:00:38.057Z
  hub: hub_blast-radius
  visibility: public
---

**`mydash` no longer exists. The app is called `launchpad` everywhere.**
Ruben, 2026-08-11: *"mydash should no longer exist and be called launchpad
everywhere."*

Measured the same day:

| repo | state | last push |
|---|---|---|
| `ConductionNL/mydash` | **archived** | 2026-05-29 |
| `ConductionNL/launchpad` | live | 2026-08-10 |

So the **repo-level rename already happened months ago** — what survives is stale
*references*, which is the actual work.

**Why:** ⚠️ I dispatched an agent to "measure and clear gate debt on mydash" as if
it were a live app in the 16-app fleet. It was reading a **stale app list in
`.claude/CLAUDE.md`** that still named `mydash` as a Core App. An archived repo
looks exactly like an unmeasured one — both have no recent runs — so
"never measured at full scope" and "retired" are indistinguishable from the
outside. Same family as [[spec-wording-a-noop-satisfies]]: absence of a
signal is not evidence of a state.

**How to apply:**
- `CLAUDE.md` Core Apps list is **fixed** (launchpad, plus an explicit retirement
  note). Any surviving `mydash` string is stale by definition.
- ⚠️ **Do not put two agents in `launchpad`.** When redirecting work away from
  mydash, the tempting move is "do launchpad instead" — but launchpad is usually
  already owned. Redirect to a *different* repo.
- Known stale references still to sweep: `opencatalogi/openspec/changes/` (several
  change dirs), and my own memory files
  `project_specter-coverage-mapping.md` (uses `app_slug='mydash'` throughout) and
  `project_fleet-opsx-apply-archive-marathon.md`.
- See [[launchpad-mydash-deploy-mismatch]] — an earlier incident from
  the same rename, where deploy targets and app id disagreed.

🔑 **A retired app in a fleet list is worse than a missing one**: it silently
buys agent time, and any "findings" it produces are work against a dead
repo that can never land.
