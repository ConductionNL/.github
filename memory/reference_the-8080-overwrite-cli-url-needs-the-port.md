---
name: the-8080-overwrite-cli-url-needs-the-port
description: "On the :8080 dev instance overwrite.cli.url was http://localhost without the port, so every link built by cron or a background job (saved-search notices) pointed at the wrong host; set it to http://localhost:8080"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

2026-10-03, Woo journey J6: links in opencatalogi's saved-search notices, written by `SavedSearchMatchingJob` from cron, pointed at `http://localhost/...`. A web request derives its own host, a CLI or cron run uses `overwrite.cli.url`, which on :8080 lacked the port. It was set to `http://localhost:8080` with `occ config:system:set overwrite.cli.url --value=http://localhost:8080`.

Related failure on the same instance: server-to-server calls (portaliq forwarding a resident action to opencatalogi) need the container to reach itself at its absolute URL; portaliq#1153 later added an "InstanceLoopback" admin setting for that.

**How to apply:** when a link or callback built outside a browser request has the wrong host or port on a dev instance, check `occ config:system:get overwrite.cli.url` before touching app code.

Related: [[site-parity-programme]] [[woo-journey-programme]]
