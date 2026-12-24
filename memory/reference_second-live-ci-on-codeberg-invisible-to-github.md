---
name: second-live-ci-on-codeberg-invisible-to-github
description: Codeberg is RETIRED (2026-08-04) — GitHub is the only forge; but ~81 .forgejo workflows still sit in 12 app repos as residue and still ran (mostly red) right up to the cutover
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-04T08:39:03.760Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

## ✅ Settled 2026-08-04: **Codeberg is RETIRED. GitHub is the ONLY forge.**

Landed in hydra the same morning — **#517** moved the image build to GitHub Actions, **#519**
corrected **16 skills** whose frontmatter still advertised *"Codeberg (primary), GitHub
fallback"* (a skill description is what the model reads when choosing where to open a PR, so that
was **live misdirection**, not stale prose), and **#520** fixed docs including an ArgoCD
`repoURL` still pointing at Codeberg — *operationally* wrong, not merely stale.

⚠️ **I briefly concluded the opposite** and told the user "the fleet runs two CI systems, so every
'fleet is green' claim is GitHub-scoped only." **Overstated.** What I measured was real; what I
inferred from it was not.

## What is still true — residue worth cleaning

- **~81 `.forgejo/workflows/` files remain across 12 app repos** (opencatalogi, openregister,
  openconnector, docudesk, pipelinq, procest, shillinq, scholiq, decidesk, openbuild, larpingapp,
  nldesign). Not yet removed as part of the retirement.
- Those workflows **did execute** on Codeberg, and **7 of 12 repos' latest task was `failure`**.
  Latest runs span 2026-07-12 → 2026-08-04; decidesk's was **03:10 on 2026-08-04, ~5h BEFORE the
  retirement landed** — which is exactly why it looked live.
- The repos exist there `archived=false`, `mirror=false`.

🔑 **Timestamps are the discriminator between "live" and "residue".** Activity that stops at a
cutover is residue; I read recency as authority without checking what changed that same morning.
**Before calling a parallel system live, look for a retirement/migration commit dated after its
last activity.**

## Still-useful mechanics

- ⚠️🔥 **The Codeberg org is `Conduction`, NOT `ConductionNL`.** The GitHub org name 404s on
  every Codeberg repo and reads **exactly** like "the mirror was deleted" — positive-control the
  **org** (`/api/v1/orgs/<name>`) before concluding a repo is absent. Same family as the nine beta
  branches referencing a nonexistent `Conduction/.github` **on GitHub**: two forges, two org
  names, and the wrong one always 404s silently.
- Task query (PAT at `~/.codeberg-token`):
  `curl -H "Authorization: token $T" https://codeberg.org/api/v1/repos/Conduction/<r>/actions/tasks?limit=5`
  → `.workflow_runs[]`. **NOTE the verdict is in `status` (`failure`/`success`/`skipped`);
  `conclusion` is null** — do not reuse GitHub's field names.
- A GitHub PR touching only `.forgejo/**` legitimately gets **ZERO checks** — GitHub never runs
  those workflows. Not a dead gate. opencatalogi#754 sat 18 days looking un-gated for exactly
  this reason (merged 2026-08-04, `ci-node:22`→`:20`).

See also [[codeberg-migration]] (now historical) · [[dead-gates]] ·
[[ncvue-semrel-publish-and-manual-fallback]].
