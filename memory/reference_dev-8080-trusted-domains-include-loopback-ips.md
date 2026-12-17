---
name: dev-8080-trusted-domains-include-loopback-ips
description: "The :8080 dev instance only trusted localhost and nextcloud, so 127.0.0.1:8080, [::1]:8080 or the WSL IP showed 'Access through untrusted domain'; on 2026-10-11 those three were added to trusted_domains"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 8db13154-ba3f-4618-9f72-4f083b089fd8.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

When Ruben "can't view 8080", check which host he opens before debugging the server. On 2026-10-11 the `nextcloud` container's `trusted_domains` held only `localhost` and `nextcloud`. Opening `127.0.0.1:8080`, `[::1]:8080` or the WSL IP gave the "Access through untrusted domain" page while `/login` on localhost returned 200 from both WSL and Windows. All three were added as trusted domains that day (a container recreate from compose may drop them again; recheck with `occ config:system:get trusted_domains`).

Also on Windows: two listeners serve 8080 (`::1` and `::`) and browsers prefer `::1`; browsers sometimes upgrade `localhost` to `https://`, which fails. Ask for `http://localhost:8080` in a private window and what exactly the page shows. In that session the real cause turned out to be the laptop needing a reset, not the server.

Related: [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]]
