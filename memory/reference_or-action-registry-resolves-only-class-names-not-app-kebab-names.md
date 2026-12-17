---
name: or-action-registry-resolves-only-class-names-not-app-kebab-names
description: "OpenRegister's lifecycle action registry cannot resolve a kebab-case action name an app registers, because the server container only routes OCA\\<App>\\ class names to the app container; declarations must name the class"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

28 Sep 2026: shillinq's posting declarations (ledger-posting-path) never ran. Each named a kebab-case action registered inside shillinq, which OpenRegister could not reach. Fix shillinq#1736: name `MaterialiseGlTransactionAction` / `EvaluateAllocationRulesAction` by class plus a `sourceSchema`; design D1 had assumed kebab names work and was amended.

**How to apply:** in any `x-openregister-lifecycle` `actions`/`requires` entry use the escaped FQCN, never a short alias, and test that every declaration resolves by walking them.

Related: [[a-lifecycle-guard-test-must-resolve-the-guard-through-the-platform-registry]]
