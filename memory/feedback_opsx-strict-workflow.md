---
name: opsx-strict-workflow
description: Spec-driven changes must go through the full opsx-* gate sequence; never hand-write spec + implementation in parallel.
originSessionId: d10d1204-8b53-44fb-8ff9-a14d0ff5aeb1
metadata:
  type: feedback
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---
When the user authorizes a non-trivial change ("implement X through openspec"), follow the canonical sequence strictly:

1. `opsx-new` (or write proposal.md first)
2. `opsx-ff` to generate the remaining artifacts
3. Read tasks.md aloud and confirm
4. `opsx-apply` to drive implementation from tasks.md
5. `openspec validate <change> --strict` before opening a PR
6. `opsx-verify` to confirm requirements are met

**Why:** The user explicitly asked me on 2026-05-10 whether I had run "ff apply validate" on the collaborative-editing-defaults change. I had written proposal/design/tasks manually then implemented in parallel, skipping the gating. The result validated, but the workflow was non-canonical and meant I didn't get the artifact-generation tooling's checks or the tasks-driven implementation discipline. They followed with "go strict" to lock the behaviour in.

**How to apply:**
- Never write spec.md, design.md, AND code in the same pass without invoking opsx-ff and opsx-apply.
- Always run `openspec validate <change> --strict` before pushing the branch.
- For any deferred work flagged during apply, stop and surface to the user (don't paper over).
- Before opening a PR with spec artifacts, confirm `openspec status --change <name>` reports "4/4 artifacts complete".
