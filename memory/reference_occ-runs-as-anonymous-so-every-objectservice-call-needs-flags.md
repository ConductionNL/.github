---
name: occ-runs-as-anonymous-so-every-objectservice-call-needs-flags
description: A console command has no user session, so ObjectService defaults to an RBAC check as Anonymous — it bit twice in one command, once AFTER files had already moved.
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

`occ` has no user session. Every `ObjectService` method defaults to
`_rbac: true, _multitenancy: true`, so the permission check runs as **Anonymous**
and is refused by any schema whose read or delete rules name a group.

🔑 **Set `_rbac: false, _multitenancy: false` on EVERY call in a console command,
not just the obvious one.** Partial application is worse than none, because the
command half-works and the failure lands mid-migration.

Measured 2026-09-03 in `opencatalogi:documents:attach-to-publications`. I set the
flags on the initial `searchObjectsBySlug` and nowhere else. Two separate
failures followed:

1. The command **listed a document and then could not load it one line later** —
   `find($uuid)` without the flags. Reads as data corruption, is a permission
   default.
2. It **moved a document's files and then could not delete the document**, so the
   file was on the publication and the now-empty document was stranded. The
   re-run then skipped that document as "metadata only", making the half-state
   permanent.

Signatures (positional args after the first are easy to get wrong, so use named):
- `find(id:, _extend:, files:, register:, schema:, _rbac:, _multitenancy:, …)`
- `deleteObject(uuid:, register:, schema:, _rbac:, _multitenancy:, …)`
- `searchObjectsBySlug($registerSlug, $schemaSlug, $filters, $_rbac, $_multitenancy)`

⚠️ Neither failure was visible by reading the code or by the unit tests, which
mock the service. Only running the command against real data found them — see
[[stand-up-a-throwaway-instance-to-run-the-e2e-suites]].

Related: [[a-fake-that-agrees-with-the-caller-cannot-fail]] — a mock cannot
disagree with the caller about a default it also assumes.
