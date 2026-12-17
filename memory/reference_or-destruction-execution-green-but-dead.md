---
name: or-destruction-execution-green-but-dead
description: "OR DestructionService::executeDestruction() fatals on an unknown named parameter; the \\Error escapes catch(\\Exception) — or#2021"
metadata:
  node_type: memory
  type: reference
  originSessionId: 49378b68-cd0b-446a-b744-4388929d2015
  hub: hub_gates-defects-behind-green
  visibility: public
---

🔥 **openregister#2021** (filed 2026-07-17, verified by reading `ebedbdd5a`, not runtime-reproduced). OR's destruction execution **cannot destroy any object**:

- Caller `lib/Service/Archival/DestructionService.php:561`: `$this->deleteObject->delete(objectEntity: $object, permanent: true)`
- Callee `lib/Service/Object/DeleteObject.php:182`: `delete(array|JsonSerializable $object, ?array $cascadeContext=null, bool $permanent=false)`

First param is `$object`, **not** `$objectEntity` ⇒ PHP raises `\Error: Unknown named parameter $objectEntity`. No `__call()` on the class (verified). The surrounding catch (`:566`) is `catch (\Exception)` — **`\Error` does not extend `\Exception`**, so it escapes.

**Why nobody noticed:** `:561` is the ONLY caller of `deleteObject->delete(` in `lib/`, and **zero tests reference `executeDestruction`**. Textbook [[orphaned-capability-defect-class]] — implemented, spec'd, CI-green, fatals on first run.

🔑 **Same bug class, same file, already documented**: the docblock at `DeleteObject.php:175-190` narrates a prior instance — reading `$object['id']` on an ObjectEntity raised a fatal `\Error` that "*previously escaped every catch up the stack, surfacing as an HTML 500 to API clients*". The `\Error`-escapes-`\Exception` hazard is endemic to this file; widen catches to `\Throwable` around delete paths.

**Matters to decidesk**: its corrected `records-management-archiving` change (REQ-RMA-005) delegates destruction to this path — fix before apply. See [[or-ships-records-management-consume-not-rebuild]].

⚠️ A parallel analysis claimed OR's dual-approval lacks a distinct-approver check — **REFUTED**, the check exists at `DestructionService.php:366-382` (compares approvers, pops the invalid one). See [[verify-subagent-claims-before-filing]].
