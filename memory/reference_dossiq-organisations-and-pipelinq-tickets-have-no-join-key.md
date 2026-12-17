---
name: dossiq-organisations-and-pipelinq-tickets-have-no-join-key
description: "A pipelinq ticket points at a pipelinq client, nothing links it to a dossiq kvkCompany (masterEntityRef empty, no kvkNumber on client), so an 'Open tickets' column on dossiq organisations would read 0 or guess by name."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Checked 2026-10-22 on :8080 by NCV-CONTROLS; not built on purpose.
- dossiq has no ticket schema (page notes say "no ticket schema"); pipelinq (app id `pipelinq`, schema `ticket`, 104 tickets) owns tickets. `ticket.client` refs a pipelinq `client`; `client` has no kvkNumber; the designed cross-app join `masterEntityRef` is empty on all clients; `kvkCompany` has no such field; `ticket.reporterOrganisation` is free text.
- Options: (a) master-data route: give kvkCompany a masterEntityRef (or the client the KvK number), have the example set link them, read tickets through a new method on dossiq's duck-typed PipelinqGateway so the column hides without pipelinq; (b) pipelinq tickets carry a party reference to a dossiq party uuid (a pipelinq schema change).
- Later, `feat/ticket-leaf-by-master-entity` gives `client-sanne` the masterEntityRef so the contact tickets card finds them.
- Related data trap on :8080: all 16 `contactmoment` objects have `contact` = null, so "Laatste contact" filters to nothing until the example set links them.
**How to apply:** before adding a cross-app count column, check the join key exists and is populated; otherwise add the key first.
