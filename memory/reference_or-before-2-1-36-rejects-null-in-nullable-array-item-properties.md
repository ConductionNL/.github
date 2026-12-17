---
name: or-before-2-1-36-rejects-null-in-nullable-array-item-properties
description: "OpenRegister before openregister #4296 (v2.1.36-unstable.20261004) did not widen nullable properties inside array items, so older instances refuse a null there; check the instance's OR version first"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

5 Oct 2026: learniq's upgrade repair BackfillReportCardGradeLines reported 294 of 398 rows failed, yet the upgrade ended as a success. Every failure: `Property 'subjectGrades.N.teacherComment' should be type 'string' but is 'null'`, though the fragment declares it nullable; the instance ran OR 2.1.34. After updating OR the back-fill completes on the next upgrade; learniq #1724 makes the step log why rows were refused. learniq's declared OR minimum still allows the broken versions (raising it is Ruben's call).

**How to apply:** when that message names a field the schema marks nullable, check the installed OR version before touching the app.
