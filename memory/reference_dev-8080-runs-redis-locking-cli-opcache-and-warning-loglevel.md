---
name: dev-8080-runs-redis-locking-cli-opcache-and-warning-loglevel
description: "Since 28 Oct 2026 the :8080 instance uses a Redis container (nc-redis) for file locking, CLI opcache with a file cache, and loglevel warning, all approved by Ruben."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

On 28 Oct 2026 Ruben answered "Yes, all three" to three :8080 config changes proposed after the WINDOW-PERF analysis:
- loglevel debug to warning (debug wrote about 20 MB of nextcloud.log per minute);
- opcache enabled for command-line PHP with a file cache, so `occ` calls start faster;
- a new container `nc-redis` (restart policy always) handling Nextcloud's file locking.
**Why:** occ-heavy refresh windows took 30-60 minutes and the debug log filled the disk.
**How to apply:** if :8080 shows lock errors or slow occ after a reset, check that nc-redis is running and the config still points at it before blaming the app. Note CLI opcache can serve stale code to occ after editing a mounted app file; restart or clear it when an occ run seems to ignore an edit.

Related: [[the-8080-refresh-window-and-its-markers]]
