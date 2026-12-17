---
name: web-and-cli-disagree-on-needs-upgrade-restart-apache
description: "When :8080's status.php says an upgrade is needed but `occ` says it is not and every app's code version matches the installed one, the web side has cached a stale state and `docker exec nextcloud apachectl -k graceful` clears it."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

On 2026-10-17 :8080 answered with an upgrade demand on the web while `occ status` reported no upgrade needed. Checking each app's `appinfo/info.xml` version against `occ app:list` showed nothing out of step.
A graceful Apache restart (`docker exec nextcloud apachectl -k graceful`) brought the login page back to 200 with no upgrade.
**How to apply:** before running `occ upgrade` because the web asks for it, compare web (status.php `needsDbUpgrade`) with CLI and with code-vs-installed versions. If only the web disagrees, restart Apache gracefully; do not upgrade.

Related: [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]]
