---
name: an-empty-string-enum-value-stored-as-null-failed-every-edit
description: "OpenRegister stored \"\" as null, and a loose in_array(null, $enum) let an enum listing \"\" keep that null, so every later edit of the object failed \"must match the type: string\""
metadata:
  node_type: memory
  type: reference
  hub: or-gotchas
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-28T05:56:14.303Z
  visibility: public
---

An optional string enum that lists `""` (e.g. pipelinq `salesContract.renewalLeadOutcome`: "", won, lost) broke every later save of the object. OpenRegister stores `""` as null; `ValidateObject::validateObject()` asked `in_array(null, $enum)` loosely, and in PHP `null == ""`, so the null was kept instead of dropped; schema preparation then refused it as not a string. It hit normal edits in the app and every example-set `change` on such an object, and one refused change makes the loader refuse the whole set.

Fixed in openregister #5000 (28 Oct 2026, strict `in_array(..., true)`). If a "should be type 'string' but is 'null'" refusal appears on an older build, that is this bug.

Related: [[or-gotchas]]
