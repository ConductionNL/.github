---
name: a-new-openspec-capability-main-spec-must-be-left-to-archive
description: "For an OpenSpec change that ADDs a new capability, do not pre-create openspec/specs/<capability>/spec.md: validate rejects a main spec with no Requirements, and a pre-filled one makes archive refuse the ADDED delta as already existing"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: f737b107-b14a-4455-8b30-9acb0adae439.md
  visibility: public
---

Seen 2026-09-19 in buildiq (`publish-widgets-to-nc-dashboard`), with the defect already visible on two older changes in that repo.

- `openspec validate` rejects a main spec file that has no `## Requirements` section, so an empty placeholder under `openspec/specs/<new-capability>/` fails.
- Pre-filling that main spec with the requirements makes `openspec archive` refuse the change's `ADDED` delta as "already exists".
- So for a brand-new capability the delta lives only under `openspec/changes/<change>/specs/<capability>/spec.md`, and `archive` creates the main spec.

🔑 When an opsx-ff subagent asks whether to create the main spec, the answer is no.
🔑 Also check the repo's `openspec/config.yaml` context before an apply run: buildiq's still said "Vue 2.7" while the repo is Vue 3.5 + @nextcloud/vue 9, and the apply agent reads it as truth.

Related: [[claude-md-mandates-a-diff-check-script-that-does-not-exist]]
