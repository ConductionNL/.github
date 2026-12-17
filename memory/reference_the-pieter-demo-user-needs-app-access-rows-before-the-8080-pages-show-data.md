---
name: the-pieter-demo-user-needs-app-access-rows-before-the-8080-pages-show-data
description: "On :8080 pieter sees empty or 403/400 pages in shillinq, humaniq and the Woo publish flow until access rows exist; the repairs are data, not code."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- shillinq: access is an `AdministrationMembership` object (no stored "active" setting; the app takes the user's first valid membership). pieter had none, so cash-position answered 400 "No administration selected". Created membership for ADM-001 role controller; the 3 BankAccount objects still carried `administrationId: adm-default` (no such administration), so the bank page stayed empty until they were PATCHed to ADM-001.
- humaniq: `/api/analytics/*` answered 403 because `AnalyticsAccess` found no administration. Fix: an `AdministrationAccess` object plus `POST /api/administration/active`.
- decidiq: Zuiddrecht meetings stored the chair as a name; patch only `chair` on the 6 live meetings. Do not re-apply the example set: its dates are relative to today and re-applying rewrites live dates.
- pieter is not in the Zuiddrecht cast, so a Woo case "assigned to pieter" cannot be written (the fragment forbids typed uids); `woo-publish` needs `assignee eq @me`, so DqPubliceren is unmeasurable as pieter. Example case is assigned to `{{cast:thomas.uid}}`.
- dossiq `case` schema is archival: DELETE answers 403 SCHEMA_ARCHIVAL_IMMUTABLE; repoint broken cases with PATCH to a valid caseType and first non-final status (dossiq then recomputes term and deadline).
**How to apply:** record before/after JSON and an undo for each repair; use the app's own API, never SQL.

Related: [[openregister-example-set-loader]] [[demo-fixture-dates-must-be-offsets-not-dates]]
