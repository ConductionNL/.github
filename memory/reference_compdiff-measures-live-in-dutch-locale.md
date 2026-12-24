---
name: compdiff-measures-live-in-dutch-locale
description: "compdiff opens the live page with browser locale nl-NL, so OpenRegister returns object data (case type and status names) in Dutch even for an English Nextcloud user; set en-GB for English board pairs"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

compdiff (design-system `scripts/screens/compdiff/compdiff.mjs`, live context around line 215) hard-codes `locale: 'nl-NL'`. OpenRegister picks the language of object data (translated case type titles, status names) from Accept-Language, so with `--lang en` the UI chrome is English but case types and statuses read Dutch ("Klacht behandeling", "Ontvangen"). That looked like missing English demo data on :8076 (23 Nov 2026, lane allpix-dq); with `locale: 'en-GB'` the same pages read "Complaint handling", "Received".

**How to apply:** for an English board comparison patch the clone locally (`locale: process.env.COMPDIFF_LOCALE || 'nl-NL'`, then `COMPDIFF_LOCALE=en-GB`) before judging data labels as DATA findings.

Related fact (same night): the shared release workflow (ConductionNL/.github `release.yml` rsync) excluded all of `docs/`, so `docs/features.json` never shipped and every app's Features and roadmap page was empty on installs; fixed in .github #953 (f21420fd, 23 Nov 2026).

Related: [[the-instrument-answers-about-something-adjacent]]
