---
name: ncvue-cnindexpage-open-modal-and-api-call-bulk-actions-reach-nothing
description: "In nextcloud-vue 2.57.1 a CnIndexPage bulk action of kind open-modal is never forwarded to the modal host, and a bulk api-call is not dispatched by the library either; wire them as handlers"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

28 Sep 2026:
- humaniq comp-collective-raise (#538): "Propose a raise" opened nothing; workaround a `kind: 'handler'` registry entry. Filed nextcloud-vue#1280.
- shillinq banking-manual-match (#1761): unmatched-items bulk actions never reached the server: the library did not dispatch the `api-call`, the URL sat outside the app route, and the required reason was never sent.

**How to apply:** wire manifest bulk actions as handlers until #1280 is fixed (check the installed version), and cover each with a test asserting the request or modal actually happens.

Related: [[a-registry-mounted-modal-with-an-open-prop-renders-nothing]]
