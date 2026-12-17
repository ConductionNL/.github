---
name: portaliq-read-state-while-integriq-sends-relaystate
description: "portaliq read the broker relay state as 'state' while integriq sends 'relayState', so every broker sign-in failed silently (fixed portaliq #1044); integriq's DigiD envelope also carries no email, so broker-only parents cannot claim an email invitation"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

About 2026-10-01.
- portaliq sent and read the relay state as `state`; integriq development uses `relayState`. Every broker sign-in failed without an error. portaliq #1044 reads `relayState` with `state` as fallback.
- Open design gap: integriq's DigiD envelope carries no email address, so a guardian who signs in only through the integriq broker can never claim learniq's email-only invitation. Options in `~/memcap-work/school-design/broker-options.md` (recommended: single-use invite link mailed by portaliq, typed code fallback).

Related: [[portaliq-guardian-invitation-and-account-join-rules]]
