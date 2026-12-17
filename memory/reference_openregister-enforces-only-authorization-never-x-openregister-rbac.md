---
name: openregister-enforces-only-authorization-never-x-openregister-rbac
description: "OpenRegister only reads a schema's `authorization` block; the older `x-openregister-rbac` (and `x-rbac-role` on transitions) is never read, so a schema that carries only that dialect has no enforced rule at all."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 2026-10-21 by the SH-ABSTRACT audit of shillinq (528 schemas): none had an enforced rule, so payroll, bank, ledger, payables and memberships were readable and writable by any logged-in user across administrations. shillinq was the only fleet app using that dialect. Converted in PRs #2057-#2059 (S0a) and #2073-#2079 (S0b); every schema now has exactly one `authorization` block and no `x-openregister-rbac` is left. A gate for it is ConductionNL/.github PR #862 (gate 121, "register schemas on an authorization dialect OpenRegister never reads").
- Same class: shillinq declared validations under the singular `x-openregister-validation`, a key OR never reads (the plural `x-openregister-validations` is read); the BBV rules were dead until renamed.
- Conversion convention used: each role becomes the Nextcloud group `shillinq_<role>` (groups are instance-wide, so prefix them), `administrator` becomes `shillinq_admin`, the `admin` role is dropped (NC admins bypass), an action no group holds is left out and OR treats it as admin-only.
- Each `authorization` block must live in exactly one fragment: `SettingsService::deepMergeConfig` concatenates lists across fragments, so a second copy duplicates or widens grants.
- Register changes reach existing instances only on the next app-version move (`occ upgrade` re-imports then); bumping the register's own `info.version` does not trigger it. PRs that touch the same `appinfo/info.xml` version line: merge in order and keep the highest timestamp.
**Why:** an unenforced rule looks enforced in the schema file and in any grep.
**How to apply:** when auditing an app's access control, check which key the schema uses before reading the rules; a missing `authorization` block means the object API is open to every authenticated user, regardless of what the UI hides. Also check `_rbac:false` call sites on session-less paths.

Related: [[declaring-read-only-authorization-denies-writes]]
