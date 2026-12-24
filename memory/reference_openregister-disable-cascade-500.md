---
name: openregister-disable-cascade-500
description: Disabling the openregister app 500s the whole instance; occ itself breaks. Recover via DB appconfig + container restart
metadata:
  node_type: memory
  type: reference
  originSessionId: cac89e9f-23e1-435c-9c7e-4008f9279b30
  hub: ops-incidents
  visibility: public
---

**Do NOT `occ app:disable openregister` on the dev fleet instance.** openregister is foundational — dependent apps (pipelinq, etc.) resolve `OCA\OpenRegister\Service\ObjectService` at command/listener registration time. With openregister disabled its autoloader is gone, so:

- The web UI returns **Internal Server Error** on every page.
- **`occ` itself fails** during `loadCommands` with `QueryNotFoundException: Could not resolve OCA\OpenRegister\Service\ObjectService` — so `occ app:enable openregister` cannot recover it (chicken-and-egg).

**Recovery (verified 2026-06-30):**
1. Re-enable directly in the DB, bypassing occ:
   `UPDATE oc_appconfig SET configvalue='yes' WHERE appid='openregister' AND configkey='enabled';`
   (DB = container `openregister-postgres`, `psql -U nextcloud -d nextcloud`.)
2. `docker restart nextcloud` to clear opcache and reload the autoloader.
3. Verify: `occ status` shows `installed: true`, and pipelinq/Mail render again.

Same opcache-driven instance-wide-500 family as the deploy+graceful incidents; `docker restart` is the lever. See [[dev-container-topology]], [[opcache-graceful-override-fatal]].
