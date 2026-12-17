---
name: never-range-delete-test-fixtures
description: Clean up test fixtures by EXPLICIT id/name only — never an id RANGE or a LIKE pattern. A range delete on the shared instance destroyed two schemas another session had just seeded.
metadata:
  node_type: memory
  type: feedback
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_git-safety
  visibility: public
---

**On 2026-07-12 I destroyed two schemas that were not mine.** Cleaning up throwaway schemas (ids 4461/4465/4466/4468/4469/4472/4473) I ran:

```sql
DELETE FROM oc_openregister_schemas WHERE id BETWEEN 4460 AND 4480;   -- ☠️
```

The range swept up **4462 `Complaint` and 4463 `Contactmoment`** — freshly seeded minutes earlier by a *parallel session*, with ids interleaved with mine. On a shared, multi-agent instance, "ids near mine" is never "ids that are mine": another session creating rows concurrently gets adjacent ids **by construction**.

**Why:** the shared dev instance has many sessions writing at once. Any range / `LIKE` / prefix predicate over auto-increment ids or generated names WILL eventually match someone else's row. Autoincrement adjacency is evidence of *concurrency*, not ownership.

**How to apply:**
1. **Record the exact ids/names you create** (a shell var, an array) and delete only those, enumerated one by one. Never `BETWEEN`, never `id > N`, never `slug LIKE 'scratch%'`.
2. **Before any destructive statement, SELECT what it would hit and eyeball the titles.** If a name shows up you did not create — stop. (This would have caught it: the output literally printed `4462 | Complaint`, `4463 | Contactmoment` — names I never used.)
3. **Guard the drop with a row count** and refuse when > 0 (that habit is what proved the tables were empty and no records were lost here).
4. Prefer the app's own API (`DELETE /api/schemas/{id}`) over raw SQL — it enforces the guards that raw SQL bypasses.

**Recovery that worked:** the schemas were EMPTY (0 objects — verified first, which is why this was survivable). `occ maintenance:repair` re-seeded them (new ids 4475/4476), and it also rewrote register 17's `schemas` array itself, so the dangling references healed. Only two empty magic tables were left, dropped by explicit name. Net data loss: none.

Related: [[no-deploy-to-shared-dev-instance]], [[no-git-clean]], [[no-destructive-git]] — same family: on a shared resource, never use a *pattern* to decide what to destroy.
