---
name: hydra-on-nextcloud-assistant-upstream-and-build-pipeline
description: "Programme from 2026-09-22/24: put hydra and hermiq on top of Nextcloud Assistant (NC 35) after talks at #nextcloudconf26 about moving OpenBuild into Nextcloud; built a working OpenRegister-flow spec builder and a 13-step issue-to-draft-PR pipeline on planninq, and drafted 19 upstream issues and PRs that are NOT posted"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 2de96f13-c99e-4aeb-a254-c4defcf4624e.md
  visibility: public
---

**Goal (Ruben, 2026-09-22):** extend Nextcloud Assistant rather than compete with it (skills and memories as its markdown files, self-learning on top), contribute upstream what hermiq learned (agents, approval gate, guardrail policy, tool access requests, model policy, budget, evaluations, run history, webhooks, voice per agent, NC Flow operation), and demo hydra on Assistant at #nextcloudconf26 (2026-09-23 13:00). Order he set on 09-23: **working example on our fork first, then issues, then PRs.**

**State at 2026-09-24:**
- NC 35 instance at http://nextcloud.local ([[nc35-dev-env-on-nextcloud-docker-dev-stable35]]), Assistant on Fireworks `deepseek-v4p1-flash` via `integration_openai` (temp demo key with spending cap; it lives only in app config).
- Spec builder flow "Hydra Spec Builder" (`ac09b3e6-...`): case in register `specifications` -> Assistant writes issue.md (skill `nextcloud-issue-writing`) -> user-task -> openspec files -> user-task. Committed to hydra `feat/spec-builder-flow`.
- Build pipeline on `ConductionNL/planninq`: issue -> clarifying questions gate -> waits for GitHub label `accepted` (`hermiq.github-await-label` polling node) -> research -> branch -> openspec -> accept gate -> code -> code review + security review skills -> summary -> **draft PR** -> final check; Talk messages per gate (spreed 25.0.0 installed). Runs: issues #638/#640, draft PRs #639/#641 (real artefacts on planninq). Reproducible from hydra `feat/build-pipeline-flow` (`seed/agents.json`, register/schema json, 5 `skills/*/SKILL.md`, `seed/setup-build-pipeline.sh`; broker credentials deliberately not scripted). Driver `~/hydra-pipeline.sh` (new/go/answer/accept/record/url), screenshots `~/hydra-demo-shots/`. Run view `/apps/openregister/flow-runs/<uuid>`, inbox `/apps/openregister/flow-tasks`. Drive the worker directly (`FlowRunWorker`, ~2 s a pass) not `cron.php`; the run endpoint takes `sync: true`.
- Branches pushed, no PRs: hermiq `feat/support-nextcloud-35`, `feat/assistant-agent-steps-and-github-tool`; openregister broker/NotificationTemplating branch (accidentally carries another lane's Dexie commit a2d7deb678); fork `rubenvdlinde/context_agent` `feat/skill-discovery-at-scale` (BM25 find_skills, 12 tests) and `feat/per-user-mcp-identity` (short-lived JWT assertion, PyJWT already in their lock).
- Upstream: only nextcloud/assistant#657 + PR #658 exist (DCO signed by Ruben, `Assisted-by` added, prose still to be rewritten in his words, CodeRabbit reply his). 19 drafts on artifact https://claude.ai/artifact/1a7EeGFsK8XBAanM45Autt (v5, 2026-09-23), incl. draft H (`integration_openai` empty-models enum) as the easiest to land. Posting order advised: review of context_agent#236 first, then agents concept + NC Flow operation + model policy; hold compliance.

**How to apply:** read [[show-upstream-issue-and-pr-text-before-posting]] and [[nextcloud-ai-contribution-policy]] before anything goes upstream; findings are in [[nextcloud-assistant-rbac-is-appapi-impersonation-with-no-scopes]] and [[a-hermiq-agent-on-nextcloud-assistant-text2text-has-no-tools]].

Related: [[hermiq-nextcloud-hermes-port]] [[spectr-nextcloud-replatform]]
