---
name: example-set-install-runs-anonymous-so-scoped-reads-return-null
description: "openregister:example-set:install runs under occ with no user, so any RBAC-scoped read in the installer (PartyService::find) returns null for a schema that refuses Anonymous, and the installer reports a misleading 'no object X to put the party on' or 'Party not found'."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Seen 24 Oct 2026 installing the Zuiddrecht set on :8080 (install exited 2, four then six party links "not written").
- Cause: `ExampleSetParties::write` and then `PartyLinkWriter::write` looked the case and the party up with `PartyService::find`, a normal read with access checks. Under `occ` the user is Anonymous, the Case schema refuses it, and `find` turns the refusal into null. The case existed (API read answered 200 for a real user).
- Fix: `PartyService::findUnscoped` (OR #4823 for the case, #4833 for the party lookup inside `importParty`/`write`); `addParty` on the request path keeps the caller's rights. Do not run the step as the system principal: the ADR-099 boundary test (`SystemOperationContextBoundaryTest`) catches that.
- The installer's read-back also reported false "written but not kept" (29 lines): date-times stored in UTC differ as strings from the written offset, and empty string stored as null. Real causes among the rest: a property the schema does not declare is dropped (supplier `description`), and case `deadline` is read-only (derived from the statutory term), so a fragment value never sticks.
- The fix skips the rights check only when a CLI install names who is linking; before merging such a bypass, trace that no anonymous web request can reach the unchecked path.
**Why:** a refusal under occ looks like missing data; a lane spent two rounds suspecting caseTypeIdentifier and missing persons.
**How to apply:** when an example-set install says a record does not exist but the API finds it as a user, suspect a scoped read in the installer (no user under occ), not the data. Check `--check` first; it only validates schemas.

Related: [[openregister-example-set-loader]]
