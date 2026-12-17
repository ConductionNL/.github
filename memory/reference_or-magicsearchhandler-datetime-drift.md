---
name: or-magicsearchhandler-datetime-drift
description: "FIXED (OR #345, merged 2026-07-12): OR had THREE copies of row→object hydration; the one findAll() actually uses (MagicSearchHandler) never applied date-time normalisation — so ANY object with a populated format:date-time was un-editable through the UI in EVERY app (400 on save)."
metadata:
  node_type: memory
  type: reference
  originSessionId: 11c30c71-bfd9-41df-8d1e-f43b9c09126e
  hub: or-gotchas
  visibility: public
---

**The bug (fleet-wide, fixed in openregister PR #345, merged 2026-07-12):** a `format: date-time` property lives in a DATETIME column, so the driver returns `Y-m-d H:i:s` (space, no `T`). That is not a valid JSON-Schema `date-time`, so writing the object straight back failed OpenRegister's OWN validation:

```
Property 'occurredAt' should match format 'date-time' but '2026-05-26 09:15:00' does not.
```

**Every UI edit is a read-modify-write**, so ANY object carrying a populated date-time was un-editable through the REST API — a hard 400 on save. Proven on two unrelated schemas: pipelinq `ticket.occurredAt` AND `lead.stageEnteredAt`.

**Root cause = handler drift.** OR has THREE copies of the row→object hydration:
| where | normalises date-time? |
|---|---|
| `MagicMapper::rowToObjectEntity` | no (fallback path, rarely used) |
| `MagicMapper/MagicStatisticsHandler::convertRowToObjectEntity` | **yes** (already correct) |
| **`MagicMapper/MagicSearchHandler::convertRowToObjectEntity`** ← the path `findAll()` ACTUALLY uses | **no** |

They agreed on TYPE semantics (both delegate to `SchemaTypeConverter`) but not on FORMAT. Fix mirrored the sibling's normalisation into MagicSearchHandler (`date-time` → `DateTimeNormalizer::formatForIso8601()`, `date` → `Y-m-d`), + injected `DateTimeNormalizer`, + 3 regression tests.

**Lessons that generalise:**
- When chasing an OR read-path bug, **find which of the three hydrators is live** before patching. I first patched `rowToObjectEntity` and it changed nothing.
- OR's own PHPStan/Psalm were reporting **6687 fake errors** because `vendor/nextcloud/ocp/OCP` is a **broken symlink to `/var/www/html/lib/public`** (a container path). pipelinq's stubs were renamed to `OCP.bak`. Restore the real v31 stubs or all static analysis is blind. Likely a root cause of "CI is broken". See [[ci-phpunit-env-vs-deployed-container]].
- App-side workaround (still useful for PHP read-modify-write): a single `sanitizeForSave()` seam that re-emits `format:date-time` as `->format('c')` — pipelinq `TicketService::sanitizeForSave()`. Only reshape values that already parse as an instant, so genuinely invalid input still fails validation. Related: [[or-object-roundtrip-save-gotchas]].
- **Repair steps cannot write OR objects without help:** no session → RBAC actor is `Anonymous` → OR fail-closes on `update` AND an RBAC-filtered `findAll` returns only the handful of rows Anonymous may read (silently normalising a fraction). Need `_rbac: false` on BOTH read and write, plus `currentUser: <an admin>` or the folder ACL denies any object that owns a file folder. 1000+ such denials were already in the log across Client/Contact/Request — it is why the AVG→DSAR migration warning fires.
