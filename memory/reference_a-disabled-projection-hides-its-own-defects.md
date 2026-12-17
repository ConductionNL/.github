---
name: a-disabled-projection-hides-its-own-defects
description: A projection that arrives DISABLED cannot be observed, so its defects are invisible by construction — dossiq's flow projection emitted UUIDs into a name-resolving node for months
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

# A projection that arrives DISABLED hides its own defects

**Found 2026-09-03** in dossiq, starting phase 2 of `workflow-definitions-to-flow`.

Phase 1 projected every `workflowTemplate` onto an OpenRegister flow and shipped
the flows **disabled**, deliberately and correctly: the old runtime still drove
cases, and an enabled projection would have moved every case twice.

The consequence nobody drew: **a disabled flow never runs, so nothing can
observe whether it is correct.** The e2e asserted the projected flows existed
and were switched off. Both true. Both useless as evidence.

Every projected flow was writing statusType **UUIDs** into `dossiq.setStatus`,
whose own description reads *"named rather than referenced by id"*. Not one of
them could have moved a case.

## The specific trap: seeds and stored objects have different shapes

The SEED json files store statuses as NAMES. The migrator was written against
those and was right about them. But the seeder **resolves names to uuids on
import**, so every STORED template carries uuids. The docblock's invariant
("statuses are carried by NAME, never by id") described the seed files and was
false of every live instance.

🔑 **Read what the RUNNING instance stores, never what the seed file contains.**
Measured live: 9 of 9 step statuses and every transition endpoint were uuids.
This is the third time this session that "measure against the instance"
overturned a documented assumption (see [absence-elsewhere] and the LHS
blocker that was in a different file than its own change proposal said).

## The rule

When a migration ships something DISABLED to be safe, the safety is real and so
is the blind spot. Before enabling — or before building on it — **prove the
artefact is correct by reading it**, not by observing that it exists. A
provenance count ("10 flows projected") answers a different question.

The cheap version: dump one projected artefact and check a field a human can
recognise. A uuid where a name belongs is visible at a glance.
