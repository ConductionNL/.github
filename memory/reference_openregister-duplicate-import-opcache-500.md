---
name: openregister-duplicate-import-opcache-500
description: "Duplicate use-imports in openregister 500'd the whole NC instance; fix = revert to HEAD + apache2ctl graceful to clear opcache"
metadata:
  node_type: memory
  type: reference
  originSessionId: f2f1f9c9-1164-47a2-8d55-1a0f1473684f
  hub: ops-incidents
  visibility: public
---

2026-06-13: the entire dev instance (every page incl. /login) returned 500 from a PHP fatal `Cannot use <X> as <X> because the name is already in use` — duplicate `use` statements in openregister `lib/Controller/DashboardController.php` (NoAdminRequired/NoCSRFRequired), `SolrController.php`, `ConversationController.php`, and (stale, opcache-only) `AppInfo/Application.php`. These were **uncommitted local breakage** (working tree had dup imports; HEAD was clean) — likely a botched codemod/merge. Fix = remove the dup lines so the files match HEAD again (`git status` then went clean).

GOTCHAS:
- Fatals appear **one file at a time** as you fix each (PHP stops at the first). Don't assume one fix is enough — scan the whole app: `for f in $(grep -rl '^use ' lib); do grep -E '^\s*use ' "$f" | sed 's/^ *//' | sort | uniq -d; done`.
- **opcache served STALE fatals** after fixes: SAPI is apache mod_php (`apache2 -DFOREGROUND`), `opcache.validate_timestamps=On`, `revalidate_freq=60`. A file whose mtime didn't change (e.g. Application.php was clean on disk but cached as the old dup version) keeps fataling until revalidation. Force it: `docker exec nextcloud apache2ctl graceful` (clears opcache, no DB-upgrade/503 risk — safer than restarting the container).
- occ CLI also fatals on these (it autoloads controllers) — so occ being broken can be a symptom, not a separate problem.

Related: [[dev-container-topology]] (custom_apps is bind-mounted; editing apps-extra/openregister propagated straight into the container). [[nextcloud-log-flood-disk-full]] (other instance-down mode — check that first too).
