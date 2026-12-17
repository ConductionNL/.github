---
name: fleet-consolidation-complete-2026-06-13
description: "2026-06-13 fleet consolidation DONE — all 16 apps' PR/worktree work tested-green + merged to development; old orchestration killed; force-push guard deployed"
metadata:
  node_type: memory
  type: project
  originSessionId: f801a21e-35d1-4e61-8b19-00af087c774e
  hub: hub_programmes
  visibility: public
---

2026-06-13: Completed a fleet-wide consolidation campaign. **development is now the superset** of all per-app work.

**What happened (A→D):**
- **A** pruned worktrees. **B** built a `consolidated` branch per app (16) by MANUAL conflict resolution of every open PR + in-flight worktree work (NOT union — union produced unbuildable code). Salvaged real code development was missing: openconnector `SourceMappingService`, pipelinq AVG(#206)+MDM(#208) lib files, openregister time-tracker DI files, opencatalogi federation-ssrf allowlist.
- **C** drove all 16 `consolidated` to GREEN (PHP unit on the **8.3 nextcloud container** since local PHP=8.2; vitest/jest, eslint, build). Fixed REAL bugs: opencatalogi `PublicationQueryService::isAnonymous/isObjectPublic` missing → 500s; openbuild #41 registry scanner (widget.widgetKey); decidesk Vue prop-mutation; pipelinq stale CSAT test; OR-API `findObjects()`→`searchObjects` drift across several.
- **D** merged all 13 real `consolidated`→`development` via PR-per-app merge-commit (clean fast-forwards; nldesign/larpingapp already contained; petstore has no development branch). Then closed **157 stale PRs** (comment+close, paced). All apps now `dev-base-open=0`.

**Codeberg throttles hit:** PR creation caps "2 similar-title/hour", "5/5min", "11/30min" → use DISTINCT titles + pace ~95s + background scripts with backoff. Close = comment+PATCH state:closed, paced ~11s.

**Orchestration:** the old racing orchestrator (7 parallel Claude sessions, ppid was a now-exited launcher → reparented to init 1065, force-pushed/`reset --hard`) was KILLED (SIGKILL the 6 surviving state=T sessions + children, reaped). A **force-push guard is now deployed** at `~/.claude/hooks/block-fleet-force-push.sh` (wired in `~/.claude/settings.json` PreToolUse/Bash) — any NEW Claude session loads it and physically cannot force-push or `reset --hard origin/<shared>`. "Correct orchestrator" = just open fresh sessions.

**STILL PENDING:**
- **Translation reconcile** ([[fleet-i18n-5lang-2026-06-12]]): the translation agent's foreign-language `l10n/*.js/.json` sit UNTRACKED in the main checkouts (openregister/procest/etc., which are checked out on `consolidated`). Must be committed+merged to development to green the parity gates. ONLY THEN delete the merged `consolidated` branches (they're harmless meanwhile).
- **9 non-dev-base PRs** left open by user choice (openregister 4→main, docudesk →beta/→main, openconnector →ship/wip, doriath #22→feature/3, petstore #1→main coverage).
- Optional: doriath 6 pre-existing PHPStan strict warnings (ShareService ??/isset, SettingsService unused const); softwarecatalog committed `.phpunit.cache` artifacts; local PHP 8.3 install (ondrej PPA present, needs user sudo).

GOTCHA: killing a SIGSTOP'd process does NOT touch its on-disk changes — they persist. The clobber risk was only ever RESUMING (reset+force-push), never killing.

**2026-06-14 follow-up — worktrees/stashes swept too:**
- Removed all defunct worktrees (12 orchestration agent worktrees under `.git/modules/*/.claude/worktrees/agent-*` — needed `git worktree unlock`+`remove -f` since lock PIDs were dead; plus /tmp/phasec-*, build-runs, gate19-worktrees) + ~40 orphaned scratch branches. Verified PRs (dev-base-open=0) + worktrees genuinely merged.
- **67 git stashes** across the fleet archived as immutable `stash-archive/<repo>-N` tags (ref-only `git tag <name> "stash@{N}"` — never touches the working tree, safe with translator's untracked l10n present), pushed to origin, stash lists cleared. ~57 superseded, ~10 flagged uncaptured.
- Recovered the GENUINELY-uncaptured (verify-before-apply via agents in /tmp worktrees off origin/development): **procest deelzaak vitest specs (PR #93), opencatalogi dashboard analytics widgets (PR #23), nextcloud-vue feature-request page-surface wiring (PR #8 — turned 3 red contract specs green)**. SKIPPED as false-positives/wrong: docudesk template-UI+batch-anon (dev re-architected under different filenames — triage file-diff missed it), openregister SSE `#[NoCSRFRequired]` (SECURITY DOWNGRADE — stream() is a fetch()-POST that CAN send CSRF token; dev deliberately requires it), nextcloud-vue useDataSource (tag older than dev; would revert GraphQL guards). LESSON: triage file-by-file diff over-flags when dev re-architected; always verify-before-apply.
- Latent dev bug flagged (unfixed): docudesk `TemplateDetail.vue`/`TemplateIndex.vue` call `navigationStore.setSelected(...)` which no longer exists on dev's nav store → throws if hit.
