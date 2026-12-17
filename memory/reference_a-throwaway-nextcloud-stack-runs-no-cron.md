---
name: a-throwaway-nextcloud-stack-runs-no-cron
description: "The stock nextcloud image runs no cron, so a fresh test stack never fires scheduled flows or background jobs; start busybox crond inside the container with the image's own /cron.sh, and restart it after every container restart"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e41c3b4a-355a-4017-8780-efa9f001d0f0.md
  visibility: public
---

2026-10-01, a client programme: the separate `rdam` stack (:8095) and `rdam2` (:8096) were built from the federation-test compose on `nextcloud:34-apache`. Scheduled flows (the nightly publiccode harvest) and queued flow runs need cron, and that image runs none.

- A host-side `sleep` loop calling `cron.php` is blocked by the `block-polling` hook, and web `cron.php` runs only one job per call anyway.
- What worked: run busybox `crond` inside the container, driving the image's own `/cron.sh` every 5 minutes.
- It does **not** survive a container restart. After a WSL crash or a `docker restart`, re-start crond on every test stack (it was needed again after each of several crashes that week).

**How to apply:** for any throwaway stack that must run flows or background jobs, start crond right after install and note it in the lane brief; after any restart check it is running before blaming a flow that "never fires". On the shared :8080 instance check `occ config:app:get core backgroundjobs_mode` first.

Related: [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]]
