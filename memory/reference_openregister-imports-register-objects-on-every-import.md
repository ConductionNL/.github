---
name: openregister-imports-register-objects-on-every-import
description: "Objects inside an app's register JSON (and register.d fragments) are imported by OpenRegister on every install, upgrade and provision run, whatever the setup wizard chose; example data belongs in a mock descriptor, which OR imports only on request"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Found 2026-10-06 on pipelinq: Ruben picked "None" for example data in the setup wizard and still got Cappuccino, Zonnereizen, tender leads and more. The wizard's None path was correct (it only wrote `demo_data_decided=skipped`). The ~257 demo records sat in `lib/Settings/pipelinq_register.json` and ~20 `register.d` fragments, and OpenRegister imports every `objects` entry each time the register is imported (install, upgrade, "Provision data").

Fix (pipelinq #2172): the register keeps only reference data every install needs (41 records: return reasons, POS roles, payment providers, default pipeline, SLA policies, audiences); example records moved to a descriptor of type mock, which OpenRegister never auto-imports, loaded only by the wizard card or `occ pipelinq:demo:seed` (`--remove` takes them out). Existing installs keep the old records (Ruben's choice).

Side findings while moving: 11 leads without pipeline/client, 10 contact moments on a removed schema and 3 duplicate clients had been silently refused on import for months. Later audit: records that only LOOK like example data (a "Goud-tier" SLA, demo skills) still ship and also need moving.

**How to apply:** when an app shows demo data the user declined, grep its register JSON and fragments for `objects` before debugging the wizard.

Related: [[a-profile-descriptor-must-not-declare-its-register]] [[setup-wizard-and-form-rules-from-the-pipelinq-review]]
