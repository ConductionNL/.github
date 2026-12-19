---
name: portal-accounts-are-made-per-contact-on-pipelinqs-client-page
description: "Ruben 18 Dec 2026: staff give a contact a portal account from pipelinq's client page (not a Clients page in portaliq); the client gets an invitation mail to set their own password; the portal follows from the client (mijn-conduction or mijn-commonground)"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  visibility: public
  originSessionId: b6a16626-5f87-459f-9f82-22ed7c747339
  modified: 2026-12-18T13:52:24.389Z
---

Three decisions (Ruben, 18 Dec 2026, AskUserQuestion), after he hit `{"error":"no_portal_account"}` signing in to mijn.conduction.nl with his own Nextcloud account:
1. **Where:** clients and contacts stay in pipelinq. On the client page (board `conduction/PqCustomer`) each contact gets **"Portaalaccount aanmaken"**. No Clients page in portaliq.
2. **Password:** an **invitation mail** with a set-password link. Staff never see a password (portaliq's `for-object` endpoint returned a generated one to the clerk; that goes).
3. **Portal:** **follows from the client**. A client records which portal it uses, so one instance serves mijn-conduction and mijn-commonground (the single app setting `object_account_portal` of REQ-PIS-OBJ-002 is amended).

**Why:** the building blocks existed (portaliq `POST /api/accounts/for-object`, invitation mail flow, ClientContactLink by verified address) but no screen used them, so the only way in was `occ portaliq:account:provision <portal> <uid> --email <addr>` on the AIO box.

**How to apply:** lane `env-portal-client-accounts-ui` (pool, prio 5) builds it, spec first. Until it lands, provision by occ on the box. See [[mijn-portals-worker-serves-portals-on-their-own-host]], [[environments-programme]].
