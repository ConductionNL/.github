---
name: a-vitest-spec-mounting-nc-vue-2-158-dashboard-page-needs-password-confirmation-mocked
description: "Since @conduction/nextcloud-vue 2.158.0 the dashboard page imports useAppInstaller, which imports @nextcloud/password-confirmation and a dialog stylesheet the vitest runner cannot load, so any app spec mounting that page fails to load unless it mocks the package."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

dossiq b55 (28 Oct 2026, nc-vue 2.158.0, schema 2.159.0): the first full vitest run had one spec, `layoutIsBuildiqs`, failing to even load (643 files, one load error).
- Chain: dashboard page -> `useAppInstaller` -> `@nextcloud/password-confirmation` -> a stylesheet from the dialogs package the test runner has no loader for. Widening the test config's inline list did not help.
- Fix that worked: `vi.mock('@nextcloud/password-confirmation')` in that spec, the same way the spec already mocks `@nextcloud/dialogs` (dossiq 1b4fb979b). Then 643/643 files, 4387/4387 tests.
**Why:** a "fails to load" red after an nc-vue bump looks like a broken import in your code.
**How to apply:** after bumping nc-vue past 2.158.0, expect any spec that mounts the dashboard page to need that mock; check the other apps (pipelinq, dossiq, portaliq) the same way.

Related: [[ncvue-beta165plus-vue27-interop-break]]
