---
name: or-deleteobject-is-a-soft-delete
description: "OpenRegister deleteObject() sets _deleted rather than removing the row, so count(*) on an OR table includes deleted objects and a successful delete looks like a no-op"
metadata:
  node_type: memory
  type: reference
  originSessionId: 038e66ae-f811-4fb6-a5e4-37f9de685447
  modified: 2026-08-02T08:25:30.896Z
  hub: or-gotchas
  visibility: public
---

**2026-08-02.** `ObjectService::deleteObject()` **soft-deletes**: it sets the
`_deleted` column and leaves the row in `oc_openregister_table_<reg>_<schema>`.

Deleting 2 duplicate skills reported `DELETED` for both, and then:

```sql
select count(*) from oc_openregister_table_2428_4349;          -- 101  ← unchanged!
select count(*) from … where _deleted is null;                 --  99  ← actually deleted
```

🔑 **A successful delete looks EXACTLY like a no-op if you count raw rows.** I very
nearly reported the cleanup as failed-and-silently-green — the opposite error to the
usual one, but the same root cause: the query didn't mean what I assumed.

**Rule: every count/assertion against an OR object table MUST filter
`where _deleted is null`.** This applies to before/after verification counts, which
is exactly where it does the most damage — a post-change count that silently
includes tombstones will "prove" nothing was created when something was, or vice
versa.

Recovery is easy while the row survives: clear `_deleted`. Export before deleting
anyway — retention sweeps eventually hard-delete.

Related: [[or-gotchas]], [[or-saveobject-put-semantic-nulls-omitted]]
(the same class of surprise on the write side).

Seen 2026-10-04 cleaning test data on :8080: deleting a hermiq agent, its session and two turns through OR's API answered 204 each, but the rows only moved to OR's trash with a two-year retention. To really remove test data, the four rows had to be removed by id afterwards. Check the table after a "successful" delete.

- 4 Oct 2026, openregister #4298/#4305: the soft delete writes through `update()`, so it fires `ObjectUpdatingEvent`. Once `UniqueConstraintListener` checked updates, it refused to soft-delete any record whose key a second record also holds, and DELETE answered 500. Those duplicates are exactly the records someone needs to delete. #4305 makes the listener skip a soft-delete update. Any listener that refuses updates must let a soft-delete through.
