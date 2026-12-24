---
name: never-show-sig-in-public-git-text
description: "Ruben: never show 'SIG'/'Sigrid'/'sig-' in branch names, commit messages, PR titles or PR bodies; describe the change by what it does. Every lane brief must carry this rule"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-10T08:56:31.688Z
  visibility: public
---

Ruben said (before 2026-11-10, repeated 2026-11-10 ~09:00Z) that SIG must not be visible in commit messages. The rule was never written to memory, so no brief carried it. By 2026-11-10 openregister had 73 commit messages on main since 8 Nov mentioning SIG/Sigrid (e.g. "(SIG H1)", "test(sig): ..."), about 470 branch names containing "sig" (`sig-pipeline/state`, `sig-lane-briefs/*`, `archive/*/sig-lanes/*`, `refactor/sig-*`, `sig/or-*`) and PR titles and bodies naming SIG.

**Why:** the repositories are public; the rating work should read as ordinary refactoring, not as score-chasing.

**How to apply:**
- Every lane, reviewer, fixer and integrator brief includes: never write "SIG", "sig", "Sigrid" or "sig-" in branch names, commit messages, PR titles or PR bodies. Name the change by what it does ("deleteObject takes a DeletionRequest", "reduce method parameters"). Write figures as "parameter-count"/"unit size", without the tool name.
- Name pipeline and brief branches neutrally (e.g. `pipeline/state`, `lane-briefs/...`), never `sig-*`.
- The file `sigrid.yaml` is fixed by the scanner; commits touching it say "analysis scope".
- Never rewrite pushed history to remove old mentions (no force-push); ask Ruben before deleting or renaming old branches.

Related: [[cloud-sessions-commit-as-ruben-never-as-claude]]
- Exception by Ruben (2026-11-10): the questionnaire Markdown lives in openregister `docs/sig/`; that path is fine, the commit/PR text still stays neutral.
