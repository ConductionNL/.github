---
name: exapp-wrappers-removed-and-repair-warn-once
description: "openklant/opentalk/openzaak/valtimo removed from dev env (2026-08-21); repair steps must not re-warn forever about unchangeable conditions; NC volume keeps empty mountpoint dirs; hermiq phpunit runs in-container, scholiq standalone"
metadata:
  node_type: memory
  type: project
  originSessionId: cfdfe0e2-fd43-4091-800b-b816ea6eb5f1
  modified: 2026-08-21T08:59:56.951Z
  hub: hub_platform
  visibility: public
---

2026-08-21: the four ExApp sidecar wrappers (**openklant, opentalk, openzaak, valtimo**) were **removed from the dev environment** — .github#533 (merged to `main`): compose mounts/env/services/volumes, keycloak realm clients, Postgres init DBs, docs. Their apps-extra gitlinks (uninitialized submodules, empty root-owned docker mountpoint dirs) were deleted too. The GitHub repos still exist; CLAUDE.md's "ExApp Sidecar Wrappers" line now only matches n8n-nextcloud as env-relevant.

**Why:** they were auto-disabled as incompatible on the NC 34 upgrade and dropped rather than fixed.

**Repair-step lesson (fixed twice the same day):** a repair warning that re-fires on every `occ upgrade` about a condition that CANNOT change is a permanent false alarm.
- scholiq#542: `RenameRegisterSlug` warned "register already uses slug 'learniq'" forever after the rename *completed* — the guard must be scoped to a PENDING rename (old slug still present), because the destination existing is the expected end state.
- hermiq#493: `MigrateAgentData` re-warned about 8 permanently unmigratable conversations every upgrade — reported uuids now persist in app-config key `agent-data-migration.unmigratable` (warn once; new rows still warn). Also: `resolveFk()`'s "nulled (row still migrated)" message was a *second* wrong warning for skipped conversations.
- 🔑 Trigger a live repair replay with `occ config:app:set <app> installed_version --value <lower>` then `occ upgrade`; run it TWICE (first run may legitimately warn+record, second must be silent).

**Gotchas hit:**
- Removing a bind mount leaves an **empty mountpoint dir inside the `nextcloud` named volume** — `ls custom_apps` still shows the app until you `rmdir` it in the container.
- **hermiq's phpunit must run inside the container** (`docker exec -u www-data -w /var/www/html/custom_apps/hermiq nextcloud php vendor/bin/phpunit`): its tests/bootstrap.php requires the server's lib/base.php whenever a server tree is present, and the host tree is "Not installed". scholiq's suite runs fine on the host.
- phpstan flow-narrowing flags a `private bool` dirty-flag set in a callee as "always false" — compare the collected list against its loaded snapshot instead of keeping a flag.
- The 8080 outage root cause: engine restart left `conduction-postgres` (alias `db`) exited mid-WAL-recovery → every NC request hung; then `needsDbUpgrade` 503 needed `occ upgrade` (ran per-app across two invocations). See [[dev-environment]].
