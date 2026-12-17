---
name: openbuild-gap-analysis-and-feature-wave-2026-07-11
description: "OpenBuild market deep-dive (2026-07-11) logged to spectr; all 8 gap-closing OpenSpec changes built, archived and MERGED (openbuild dev + nc-vue beta.173)"
metadata:
  node_type: memory
  type: project
  originSessionId: 2d8c6305-0c5e-4ec2-a856-a1c1a503ee6d
  hub: hub_programmes
  visibility: public
---

OpenBuild app-builder deep-dive + full feature wave, 2026-07-11.

**Analysis**: report at `apps-extra/OPENBUILD-MARKET-DEEPDIVE-2026-07-11.md` (uncommitted, apps-extra umbrella has no remote). Key: OpenBuild is category-of-one on Nextcloud; P0 gaps were AI copilot, live preview, undo/redo, workflow automation surface, form logic; sovereignty lane (EU OSS-first procurement June 2026, openDesk no low-code, NC ISV 600→6000 apps) is the open market position. Logged to **spectr register** (dev instance, register `spectr`) under `sourceRef` prefix `deepdive-2026-07-11`: 18 competitors, 94 competitorFeatures, 16 canonicalFeatures (P0-P2 gaps, appRef=openbuild app record), 10 insights.

**Shipped (all MERGED same day)**:
- nc-vue beta: #152 manifest-edit-history (createManifestEditHistory + composable), #153 manifest-form-logic (form steps/visibleWhen/validation, schema v2.19.0); published as **@conduction/nextcloud-vue 1.0.0-beta.173**.
- openbuild development: #137 page-editor-coverage (map/roadmap/search/wiki sub-editors), #138 data-scopes-authoring (AccessEditor; fixed pre-existing authorization-strip bug in SchemaDesigner), #139 ai-copilot-prompt-to-app (CopilotService via MCP invokeTool + TaskProcessing, /api/copilot/*), #140 automation-designer (AutomationCompilerService → notifications/lifecycle/schedules/RuleSets; fixed RuleEngineService dispatcher no-op), #141 builder-undo-redo (session-scoped, fixed version-bleed + versionSlug-watcher-never-reloads bugs), #142 form-editor-logic (FormStepsManager auto-assign-on-save, VisibleWhenBuilder, FieldValidationBuilder).
- All changes archived in openspec (2026-07-11-*), specs synced to main specs.

**Why**: user asked for gap specs on development branch of the bespoken app, sonnet apply/verify/archive, wip branches, local tests + admin merge, leaves in the right upstream repo.

**Open debris / follow-ups**:
- 27 pre-existing vitest failures on openbuild development (Step1Basics/Step4Review fromMdiJs icon-catalogue stub, DashboardAppsListWidget, vitest/manifest.spec.js) — predate the wave, confirmed on baseline by 3 agents.
- ~34 pre-existing stylelint errors + 36-locale check-l10n-parity.js gate broken (not npm-wired).
- Playwright e2e specs for all 6 openbuild changes are written but not live-run (no deploy to shared dev instance) — run via CI or a dedicated env; SchemaDesigner e2e quarantined per openbuild#41.
- automation-designer: approval action reserved (needs OR human-task primitive); manual+run-synchronization matrix cell blocked (no OpenConnector on-demand sync primitive).
- data-scopes: own-records/condition scopes capability-gated on `openregister.authorization.scopes` — OR-side leaf requirements filed in the archived proposal, OR only supports group scopes today.
- CnFormPage does NOT honour legacy flat required/pattern (verified beta.173) — editor normalises them to validation{}.

**Gotchas learned**: [[parallel-bash-calls-cwd-race]] — parallel Bash tool calls share/interleave cwd (caused a worktree created from the wrong repo AND two sonnet agents cross-editing each other's worktrees; fix = explicit cd/git -C in every call, ban git stash for parallel agents — stash is per-repo shared across worktrees). openspec strict validator: requirement BODY must contain SHALL/MUST before any blockquote; `> @e2e exclude` goes AFTER the body paragraph. Codeberg gitea API admin-merge: POST /pulls/{n}/merge {"Do":"merge"} works with admin token even 1-approval rulesets. Containerized phpunit leaves root-owned coverage/ dirs in worktrees — delete via docker run.
