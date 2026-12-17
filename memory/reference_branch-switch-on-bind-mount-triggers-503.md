---
name: branch-switch-on-bind-mount-triggers-503
description: Switching a bind-mounted app checkout to a branch with a different appinfo version makes the whole shared NC instance 503 (needsDbUpgrade) until occ upgrade runs
metadata:
  node_type: memory
  type: reference
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-19T10:26:10.346Z
  hub: dev-environment
  visibility: public
---

# A branch switch on a bind-mounted checkout 503s the whole instance

2026-08-19, decidesk. Switching the shared checkout from
`feat/tool-taxonomy-subject-action` (app 0.4.7) to a development-based
branch (0.4.6) changed `appinfo/info.xml`'s version. Nextcloud saw the
version change and set `needsDbUpgrade: true` → **every request 503s**,
for every user and every parallel agent (an e2e agent's "login form never
appeared within 30s" was this, misread as a login/setup issue).

**Why:** `custom_apps/<app>` bind-mounts the host checkout ([[no-deploy-to-shared-dev-instance]]);
the running instance reads the checkout's version live. Any branch switch
that crosses an app-version bump (either direction — downgrade also counts)
demands an upgrade run.

**Fix:** `docker exec -u www-data nextcloud php occ upgrade` (took >3 min;
run backgrounded). `status.php` is the instrument: `needsDbUpgrade: true`
distinguishes this from maintenance mode (`maintenance: true`).

**Rules:**
- After ANY branch switch in a bind-mounted app checkout, curl `status.php`
  before blaming tests, login, or the network.
- A 503 on the shared instance while agents run e2e = check
  `needsDbUpgrade` first; their failures are downstream noise.
- Seen same day: `occ upgrade` logged a pre-existing repair warning
  "Governance RBAC scope backfill skipped: Schema slug 'governancebody' is
  not carried by register 'decidesk'" — unrelated to the 503, tracked
  separately.
