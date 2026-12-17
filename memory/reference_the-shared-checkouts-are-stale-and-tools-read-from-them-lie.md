---
name: the-shared-checkouts-are-stale-and-tools-read-from-them-lie
description: "The workspace .github and hydra checkouts are months behind, so a gate run out of them returns a confident wrong number instead of an error"
metadata:
  node_type: memory
  type: project
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-12T12:54:16.585Z
  hub: hub_ci-stale-world
  visibility: public
---

Measured 2026-09-12. Two shared checkouts in `apps-extra/` are far behind their
remotes, and both are read as if authoritative.

**`.github` sat at 2026-09-08, 64 commits behind `origin/main`.** Its
`hydra-gates/scripts/lib/check_e2e_coverage.py` had no `github_anchor_ref`, the
function .github#753 added so GitHub's `scenario-` prefixed anchor form
resolves. Running the dossiq citation audit against it reported **181 credited
and 23 citations whose anchor matched no scenario**, and I was one step from
reporting a 23-citation regression. Same tree, same extractor, current gate:
**206 credited, 4 unresolved**.

🔑 The reason it lies rather than errors: `extract-citations.py` carries a
pre-#753 shim, `if not hasattr(g, "covering_ref")`, which silently takes over on
an old gate. A compatibility fallback turns "wrong tool" into "plausible
number".

**`hydra` sat at 2026-09-02 on branch `feat/wbso-uren-skill`.** CLAUDE.md
mandates `hydra/scripts/diff-check.sh` as the only check to run while building.
It is not there, and not on hydra's `main` either: hydra#659 merged it into
hydra's **`development`** (its default branch is `main`, and `main` is six
commits behind `development`). So the mandated tool is reachable from no branch
the workspace has checked out.

**Read the current file out rather than moving a shared checkout** — another
session is usually working in it:

```sh
git -C .github fetch origin main
git -C .github archive origin/main hydra-gates/scripts/lib | tar -x -C /tmp/gate-current
PYTHONPATH=/tmp/gate-current/hydra-gates/scripts/lib python3 <extractor> \
  /tmp/gate-current/hydra-gates/scripts/lib/check_e2e_coverage.py . out.csv

git -C hydra fetch origin development
git -C hydra show origin/development:scripts/diff-check.sh > /tmp/diff-check.sh
```

Before quoting any gate number, print the gate's provenance. `git -C <dir>
log -1` and `git rev-list --count HEAD..origin/<branch>` cost nothing.

## It is not only the shared tool repos: an APP checkout sitting on an old
## feature branch will misreport a whole programme

2026-09-19. Asked what portaliq's traffic monitoring still needed, I read
`openspec/changes/portal-traffic-analytics/tasks.md` out of the working
checkout and reported **4 of 35 tasks done, "entirely unbuilt", "weeks, not
hours"** to Ruben, and planned a build around it.

The checkout was parked on `fix/deep-links-in-the-index-php-url-form`. On
`origin/development` the same programme was **100 of 103 tasks** across FIVE
changes (analytics, reporting, visitors-and-geo, outcomes, experiments), with
the collector, three schemas, five services, the built client, a pixel
fallback and session recording all shipped. The three open tasks were one
deferred test and two cross-repo notes.

🔑 **An app repo is as stale as the tool repos, and its openspec tree is the
thing most likely to be read as a status report.** Before quoting ANY task
count, feature inventory or "does X exist" answer:

```sh
git -C <app> fetch -q origin development
git -C <app> rev-list --count HEAD..origin/development   # 0 or you are reading history
```

Better still, read the artefact out of the ref rather than the worktree:
`git -C <app> show origin/development:<path>`. `grep -c '^- \[x\]'` over a
branch nobody has merged answers a question about the past, and it looks
exactly like an answer about the present.

The tell that should have stopped me: the plugin repo already emitted a
`<script src=".../api/traffic-client.js">` tag. A half nobody built does not
usually have its other half already calling it.

Related: [[the-actions-runs-api-intermittently-answers-a-stale-page]], [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]], [[check-for-a-parallel-fix-before-building-one]].
