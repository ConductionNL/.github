---
name: hydra-dep-check-states
description: "Hydra supervisor dep-check distinguishes closed/open/missing/error — only 'open' really blocks; 404'd issue refs (migration artefact) treated as merged"
metadata:
  node_type: memory
  type: reference
  originSessionId: c0de378c-c133-476c-a2d7-7c3f8e7000f4
  hub: hub_platform
  visibility: public
---

`hydra-supervisor.sh` `find_next_build` dep enforcement uses a python heuristic against `<spec>/hydra.json::depends_on`. Each dep's tracking issue is queried via Forgejo `/api/v1/repos/{repo}/issues/{num}` and resolved to one of:

- `closed` → really merged, don't block
- `open` → real open dep on this forge → block
- `missing` (HTTP 404) → stale URL post-migration / retired issue / typoed number; trust spec dir on dev as evidence of merge
- `error` (network/timeout/parse) → transient; be permissive — dep gate is an ordering hint, not a hard contract

Only `state == 'open'` adds to the blocked list.

**Why this matters (the bug it fixed):** the Codeberg migration (2026-05-29) rewrote `issue:` URLs in hydra.json from `github.com/ConductionNL/X` to `codeberg.org/Conduction/X` but issue NUMBERS don't carry across forges. Examples seen 2026-06-05:
- `openregister/pluggable-integration-registry/hydra.json` → `codeberg.org/Conduction/openregister/issues/1307` (404 on CB — was a GH number)
- `pipelinq/integration-calendar/hydra.json` → `…/issues/1308` (404)
- `pipelinq/integration-email/hydra.json` → `…/issues/1309` (404)

Old code: `urlopen` raised `HTTPError`, caught generically, returned `''`, `'' != 'closed'` → BLOCKED. ~22 downstream specs froze for ~6 days post-cutover.

Commit chain that built the full fix:
- `65f07b37` — cross-forge URL heuristic (github URL while host is codeberg → trust)
- `d8a49049` — missing dep_hydra dir + null dep_issue_url → trust
- `64110287` — issue_state() returns `closed|open|missing|error`; only `open` blocks

Sibling check (separate concern: serialize specs sharing a dep) is naturally permissive on 404 — exception path falls through label/PR checks without blocking.

**When this memory matters:** if you see `[supervisor] X#N: deps not merged: <slug> — skipping` for the same downstream cluster across many cycles AND the dep slug's hydra.json issue URL returns 404 on the active forge, the patch is the right shape. Same applies to any future migration that rewrites tracker URLs without preserving numbers.

Related: [[codeberg-ip-abuse-governor]], [[github-to-codeberg-migration]], [[fleet-opsx-apply-archive-marathon]]
