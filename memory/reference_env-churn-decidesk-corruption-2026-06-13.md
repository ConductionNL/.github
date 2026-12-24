---
name: env-churn-decidesk-corruption-2026-06-13
description: 2026-06-13 dev env flapping 500/503 from an external orchestration rewriting fleet working trees mid-flight; decidesk left broken + disabled locally
metadata:
  node_type: memory
  type: reference
  originSessionId: 1c8ba10f-dcac-4166-90b6-e2c448596c11
  hub: dev-environment
  visibility: public
---

2026-06-13: the dev container (`nextcloud` @ :8080) was repeatedly flapping **500 (PHP syntax/parse errors) and 503 (needsDbUpgrade)** while an external orchestration was actively rewriting fleet working-tree files (bind-mounted → live). Symptoms seen within one hour:
- `getAppVersion(): must be string, array returned` → an app's info.xml had **multiple `<version>` tags** (decidesk had 3–4 stacked). One `<version>` only, or every OR API 500s (AppManager enumerates app versions).
- Transient `syntax error, unexpected token "<<"` in `pipelinq/appinfo/routes.php`, `docudesk/appinfo/routes.php`, `docudesk/lib/Controller/PolicyController.php` — files briefly held partial/merge-marker content mid-write, then went clean again (lint clean minutes later). **`git status` showed no diff** because the rewrite churns then restores. Don't chase it — it self-heals per-file but flaps for a while.
- `needsDbUpgrade: true` → 503 on ALL apps; fix `occ upgrade` (also bumped opencatalogi 0.7.38).
- **shillinq** had 1 real `<<<<<<<` conflict marker file.

**decidesk is comprehensively broken** (separate from the churn): 14/139 `lib/*.php` files have syntax errors (botched bulk refactor — e.g. incomplete `registerService(new EngagementService(` in Application.php:480, docblock missing `/**` in BoardVotingController.php:133) + l10n nl.json/en.json invalid JSON. **Disabled locally** via DB (`UPDATE oc_appconfig SET configvalue='no' WHERE appid='decidesk' AND configkey='enabled'` + container restart) so it stops fataling app-service registration and 500-ing the OR API. NOT delivered/fixed — it's an in-progress someone-else operation; re-enable once their repair lands. `occ app:disable decidesk` won't work (occ itself boots the broken app) — use the DB flag.

Lesson: when the env flaps mid-task, verify features at the **API layer** (curl the endpoint) rather than fighting the browser; deliver via worktree off `origin/development` (delivery doesn't need the local env). Related: [[gate19-live-verify-deploy-reality]] (needsDbUpgrade 503, deploy drift), [[fleet-behavioral-ui-coverage-2026-06-09]] (orchestration force-pushes/rewrites repos mid-run).
