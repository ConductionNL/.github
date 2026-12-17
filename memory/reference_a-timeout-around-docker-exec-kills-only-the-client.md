---
name: a-timeout-around-docker-exec-kills-only-the-client
description: "timeout 1200 docker exec … occ upgrade killed the docker client at 20 min while php occ upgrade kept running inside the container in maintenance mode; the lane read it as finished and handed back"
metadata:
  type: reference
  node_type: memory
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-28T18:37:49.911Z
  hub: dev-environment
  visibility: public
---

Live pass batch 2, 28 Sep 2026: the lane ran `timeout 1200 docker exec -u www-data nextcloud php occ upgrade -n`. At 20 minutes `timeout` killed the `docker exec` client. The PHP process inside the container (PID 3317) kept going for another ~25 minutes on shillinq's register import, with maintenance mode ON and `needsDbUpgrade true`. The lane had no way to see the exit code and handed back "interrupted"; a second `occ upgrade` started then would have collided with the first.

**Why:** `docker exec` streams a process that belongs to the container; signalling the client detaches, it does not stop the process. Register imports on a fleet instance take longer than any comfortable timeout.

**How to apply:** never wrap `docker exec … occ upgrade` in `timeout`. Run it in the background and watch the in-container PID (`docker exec nextcloud test -d /proc/<pid>`) with a Monitor, then read `occ status` for `maintenance: false` and `needsDbUpgrade: false` before anything else. If a previous run was cut off, check for a live `occ upgrade` PID inside the container before starting another. Also: `occ upgrade` sets `loglevel` to 0 (debug) and leaves it there; `nextcloud.log` was 23.7 GB after the day. Related: [[occ-upgrade-on-a-mounted-clone-can-wipe-src]], [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]].
