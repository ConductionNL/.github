---
name: pipelinq-demo-dataset-rows-steal-caller-lookups-from-the-example-set
description: ":8080 still holds pipelinq's optional '[Demo]' dataset (seeded 30 Aug and 5 Sep), whose three Anna Jansens carry +31612345678 and win the caller lookup over Sanne de Vries; `occ pipelinq:demo:seed --remove` deletes exactly those rows."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 29 Oct 2026 while measuring PqWerkplekKlant and PqGesprekAfronden: the number 0612345678 resolved to "[Demo] Anna Jansen", not Sanne (fff707d3).
- Source: pipelinq `DemoSeedService` (`lib/Settings/demo_seed_data.json`), chosen in the setup wizard; appconfig `demo_dataset=demo`. Seeded three times, so three Anna Jansen copies (44fac7b0, a1930acc, 953ae5dc) all carry the phone number.
- Removal: `occ pipelinq:demo:seed --remove` deletes only objects whose name starts with "[Demo]", duplicates included; afterwards set `demo_dataset` to none. Its 23 tickets and 3 tasks were already on the purge list, the 29 clients, contacts, pipelines and products were not (residue-6 file under PURGE-27OCT).
- Same family: the 27 Oct concurrent example-set install left unrecorded duplicates (Anna de Vries twice, 15:58:11 batch); the duplicate has no contact so "Bericht versturen" stays disabled on it, which is data, not code.
**How to apply:** when a spec step picks the wrong client by name or phone, look for demo or concurrent-install residue before changing code; point a spec at the set record's uuid.

Related: [[8080-is-an-example-environment]]
