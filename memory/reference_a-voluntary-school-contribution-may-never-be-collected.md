---
name: a-voluntary-school-contribution-may-never-be-collected
description: "A Dutch voluntary parental school contribution must say it is voluntary, gets one reminder at most and never goes to collection; a guardian may decline; shillinq enforces this"
metadata:
  type: reference
  node_type: memory
  hub: hub_business
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq/shillinq decisions D28/D30, 2026-09-28.

- Invoice text: "Deze bijdrage is vrijwillig. Uw kind doet mee, of u nu betaalt of niet." and the line ends with "(vrijwillig)".
- Dunning: stage 1 once only, no collection costs, no interest, no term or IBAN pressure, never to an incasso agency.
- A guardian can decline (`declined` state on ARInvoice 0.15.0, voluntary contributions only); then dunning never runs.
- Enforced in shillinq `tickInvoice`, `executeStage`, `transferToIncasso`, templates `tpl-dunning-voluntary-contribution-nl/-en` (#1704, #1724).

Background (not stated in the session, verify before citing): since 2021 Dutch law says a voluntary parental contribution may not exclude a child.

**How to apply:** any school fee or payment work (shillinq, portaliq pay screen) must keep these constraints.
