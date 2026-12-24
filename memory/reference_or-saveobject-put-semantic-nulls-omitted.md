---
name: or-saveobject-put-semantic-nulls-omitted
description: OpenRegister ObjectService::saveObject() is PUT-semantic — a partial update payload NULLS every schema property you omit (silent data loss). Carry all existing fields forward on any partial write.
metadata:
  node_type: memory
  type: reference
  originSessionId: 5aa98086-5c1a-4108-a68a-f4c080302f3c
  hub: or-gotchas
  visibility: public
---

🔥 **OpenRegister `ObjectService::saveObject()` update path is PUT-semantic, not PATCH.** `SaveObject::fillMissingSchemaPropertiesWithNull()` (openregister `lib/Service/Object/SaveObject.php`) sets **every schema property absent from the payload to null**. So a "partial" update that writes just one or two fields SILENTLY NULLS everything else on the object — including lifecycle `status`, FKs, and any human-entered values.

Found 2026-07-15 building the hrmq #68 cross-app leaves: three of four (receipt-ocr, offer-esign, interview-scheduling) each intended a partial write (prefill a couple of Expense fields / stamp an Application signing status / persist an Interview `calendarEventUid`). The naive "save only the fields I changed" would have nulled `Expense.status` / `Application.status` / the Interview's other fields — the exact opposite of the human-in-the-loop / no-auto-hire guarantees the specs promised. Would have passed every unit test that only asserts the changed field, and been invisible until a live run.

**Rule:** any hrmq service doing a partial update MUST read the current object and carry ALL existing fields forward in the merged save payload (a repository/merge helper is the clean shape — see `ReceiptExtractionRepository`, `OfferApplicationRepository`, `InterviewRepository` — each owns the read-merge-save so the PUT-semantic is handled in one place). NEVER hand `saveObject` a payload containing only the mutated keys.

**Test for it explicitly:** assert that after your partial write, an UNRELATED field (esp. `status`) is byte-unchanged from a non-initial value (e.g. update an object in `submitted`/`aanbod` state and assert the status survives). A test that only checks the field you meant to change will pass on the buggy code.

Same defect class as the fleet's silent-dead-feature findings ([[orphaned-capability-defect-class]]) — green tests, dead/destructive behavior, only a live run or a field-preservation assertion catches it. Related: [[or-object-roundtrip-save-gotchas]], [[or-objectservice-api]].
