---
name: removing-vendor-from-a-folder-that-backs-a-running-instance
description: A disk cleanup that deletes untracked vendor/ folders breaks a live Nextcloud instance whose apps are mounted from that folder; a /proc cwd check does not see a container mount.
metadata:
  type: reference
  node_type: memory
  hub: ops-incidents
  visibility: public
---

On 2 Oct 2026, clearing disk for the build-all programme, I removed untracked `vendor/` and `node_modules/` from `~/memcap-work/lq-throwaway/apps/*`. That folder is the app mount of a RUNNING throwaway instance (containers `lqtmp-nc`, `lqtmp-db`, port 8090). My "is it in use" test was `ls -l /proc/*/cwd`, which only sees host processes; a container bind mount has no host cwd. I had also noted hours earlier that lq-throwaway must stay untouched, then put it in the loop's list anyway.

Repair took ten minutes: `composer install` in the seven apps with a lockfile, and `vendor/` for calendar, contacts and deck extracted from the matching `nextcloud-releases` tarballs. No git work was lost.

**Why:** vendor is regenerable for a clone, but it is runtime for a mounted app.

**How to apply:** before removing dependency folders anywhere, list bind mounts (`docker inspect -f '{{range .Mounts}}{{.Source}}{{"\n"}}{{end}}' $(docker ps -q)`) and skip every folder under one; keep an explicit skip list in the cleanup command and re-read it before running. Related: [[clean-and-pushed-does-not-mean-idle]].
