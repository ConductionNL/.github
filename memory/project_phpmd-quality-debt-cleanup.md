---
name: phpmd-quality-debt-cleanup
description: Fleet phpmd/lint debt cleanup — pipelinq 610 findings + OR + hydra gate FP; 3 PRs to development
metadata:
  node_type: memory
  type: project
  originSessionId: d0e12be3-3083-429a-94a5-f8d49e435a2c
  hub: hub_programmes
  visibility: public
---

**2026-07-05 — pre-existing quality-debt cleanup, 3 PRs ✅ALL MERGED→`development` (codeberg, squash+force, admin authority after local verify; branches auto-deleted).** User: "fix all findings" = full mechanical refactor to phpmd=0, NOT baseline. Scope split earlier: nc-vue→beta, everything else→development.

- **pipelinq PR#337** (`chore/phpmd-quality-cleanup`, v0.5.33→0.5.34): all **610 phpmd findings across 123 lib/ files** fixed, behaviour-preserving. Done via 4 disjoint worktree chunks (A=Service A-K, B=Service L-Z+Lifecycle, C=BackgroundJob+Listener+AppInfo, D=Controller+Repair) fanned to parallel subagents, then combined onto ONE branch off origin/development (base was exactly dev tip, file-sets disjoint → `git diff | git apply` clean). Verified by ME on the combined tree: **phpmd (no baseline)=0 across all 123**, phpcs(lib scope)=0 errors, php -l clean, **full unit suite 1474 pass/0 fail**. Fix kinds: MissingImport→use; ElseExpression→guard/default-then-override (NO ternaries — repo phpcs `Squiz.PHP.DisallowInlineIf` bans ALL inline-if); Short/LongVar renames (named-arg call sites updated in lockstep); Cyclomatic/NPath→private-helper extraction incl. closure-dispatch tables replacing big switches; justified `@SuppressWarnings` matching repo convention on cohesive hotspots. phpmd is NON-enforced in pipelinq pre-merge gate (`composer phpmd`||echo); cleared anyway.
- **openregister PR#272** (`chore/lint-and-deadcode-cleanup`, 0.2.17-unstable.8→9): phpmd 4→0 (extract helpers + 1 class-level suppress on SemanticTypeResolver); phpstan 1→0 (pre-existing un-baselined nullsafe in ConfigurationSettingsHandler::getVersionInfoOnly); removed vestigial publishing chain (`SettingsService`/`ConfigurationSettingsHandler::updatePublishingOptions` — `openregister`-ns appconfig nobody reads; opencatalogi has separate impl; tracked by openspec remove-solr-and-publishing) + superseded `TimeEntryService`+`TimeLink`/`TimeLinkMapper` (table `openregister_time_links` ≠ live `TimeTracker*` on `openregister_timetracker_links`). Zero dangling refs. 2 pre-existing SemanticTypeResolverTest allOf-inheritance failures confirmed on HEAD (not ours).
- **hydra PR#67** (`fix/no-admin-idor-delegated-guards`): gate-7 heuristic taught 2 delegation patterns → OR sweep **399→113** FPs, no TP weakening (decidesk#44 locked, 30→43 tests). Pattern 1 = private guard-helper delegation before first mutation (app-agnostic; clears pipelinq `guardCase()` controllers). Pattern 2 = ObjectService/*Mapper RBAC delegation SCOPED to `namespace OCA\OpenRegister` only (leaf apps still need explicit guard). Residual 113 legit (domain-service delegation deliberately not auto-cleared, external gateways, real gaps). Deferred Qs: OR domain-service allowlist? leaf opt-in marker? bulk-exempt gateways? fleet re-baseline?

**Gotcha caught:** naive ElseExpression→default-then-override on `if(is_array)…else…` broke `HaalCentraalClient::normalisePerson` (unconditional `(string)` cast of an object field → `Array to string` E_WARNING on real BRP payloads). Fixed to reassign→is_array-extract→cast. Audited whole diff for the shape — no others. **Lesson: default-then-override is only safe when the default branch has no side-effects; array/object-shaped fields need reassign-then-cast.**

**Combine mechanics that worked:** 4 worktrees detached at same base (=origin/dev tip), disjoint files → fresh worktree off origin/development, `git diff --binary` per chunk (excludes untracked scratch: *Orig.php backups, pq-*.sh helpers, vendor) → `git apply`. To run tests on combined tree: `cp -r` real vendor into worktree (writable, mine) + host `composer dump-autoload -o` (re-roots PSR-4/classmap to /work/lib) + phpunit via `php:8.3-cli` container. Symlinked vendor autoloads OLD checkout lib — the trap.

Related: [[always-fix-preexisting]] [[no-mock-fixes-real-functionality]] [[parallel-agent-worktrees]] [[gate19-live-verify-deploy-reality]]
