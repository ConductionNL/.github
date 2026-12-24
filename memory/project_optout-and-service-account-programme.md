---
name: optout-and-service-account-programme
description: 04-08 Oct 2026 programme: fleet opt-out-before-send, service accounts for every no-session write, Berichtenbox client, DSO single intake; done, with open items for Ruben
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
Finished 2026-10-08. Ledger: ~/memcap-work/fleet-appdir/notifier-investigation.md (every PR and decision, dated).

Built and merged: opt-out check before every citizen send in integriq/OpenRegister/dossiq/pipelinq (hydra contract opt-out-before-send, per purpose, probe flag, 7-year decision log, hashed BSN, log redaction on erasure); service accounts instead of `_rbac:false` writes for every public path and background job (integriq consumers, pipelinq portal + messaging, dossiq BackgroundServiceAccount for ~14 jobs and listeners); real Berichtenbox client (Logius TAH 1.6.4: ebMS adapter + WUS ValidateAbonnementen; the old "BBK 1.7 REST/OAuth" interface never existed); DSO verzoek becomes a case only through dossiq's listener (integriq handoff retired).

**Why:** Ruben ruled repeatedly that a write without a logged-in user runs as a configured service account, never with RBAC off (ADR-099); see [[grep-a-public-path-pr-for-rbac-false-writes-before-merging]].

**How to apply:** open items needing Ruben: Logius aansluiting for Berichtenbox (spec Q1-Q9 in integriq openspec/changes/berichtenbox-client); SMS short-link setup check (not chosen); nextcloud-vue step editor Escape + extra tab stop; dossiq EmailPdfRetryJob parked until a filinq adapter exists.

Durable facts found in this programme: Digikoppeling ebMS2 koppelvlakstandaard (31 May 2024, section 5.11.2) treats HTTP 503 as recoverable and 3xx/4xx as errors, which is why a refused intake answers 503. Logius suspended the Berichtenbox successor (FBS/BBO) migration in June 2026; no BBO interface is published. There is no public static list of DSO activity codes: STAM identifies an activity by `Activiteit-id` and `imow-id` (pattern `nl.imow-(gm|pv|ws|mn|mnre)[0-9]{1,6}...`), codes differ per location and bevoegd gezag, and the only listings are DSO APIs that need an API key; the mapping table ships no codes (demo rows use gemeentecode 0000). Open work was filed as issues on 2026-10-08: integriq#2605-#2611, dossiq#3452-#3459, openregister#4472-#4475, nextcloud-vue#1383, learniq#1844/#1845, .github#828, pipelinq#2304 (integriq#2434 reused for the cron OOM).
