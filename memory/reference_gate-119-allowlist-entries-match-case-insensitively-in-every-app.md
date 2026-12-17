---
name: gate-119-allowlist-entries-match-case-insensitively-in-every-app
description: "In hydra gate 119 (procedure-code ratchet) allowlist paths match case-insensitively and across all apps, and directory names count too, so excusing one app's file can excuse another's"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- 10 Oct 2026: adding integriq's `lib/Controller/DSOController.php` (a DSO wire adapter) to `allow.pathPrefixes` in `procedure_code_tokens.json` also excused dossiq's `lib/Controller/DsoController.php` (case-workflow code); the entry was removed. The 25 exact integriq DSO-LV paths are global too.
- Baselines per app in `.procedure-code-baseline.json` (10 Oct: dossiq 176, opencatalogi 25, integriq 10, shillinq 10, pipelinq 3, portaliq 3, filinq 1); the ratchet may only go down.
- 12 Oct 2026: `lib/Service/Termijn/DayCount.php` pushed dossiq from 206 to 207 only because of its `Termijn/` path segment; moved to `lib/Service/Term/`. Lanes had not run the gate locally.

**How to apply:** after an allowlist edit, re-run the gate on every app with a similar path; grep new file paths, not only class names, for procedure words.

Related: [[procedures-are-configuration-code-is-generic]]
