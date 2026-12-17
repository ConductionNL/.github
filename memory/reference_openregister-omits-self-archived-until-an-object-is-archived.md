---
name: openregister-omits-self-archived-until-an-object-is-archived
description: "OpenRegister leaves the archived key off @self until an object is archived, so a visibleWhen of '@self.archived eq null' is false on every working object (undefined is not null) and hid seven daily dossiq actions; use op 'empty'"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

2026-10-04, dossiq#3265: seven daily case actions (Add party, Link object, Log contact, Generate document, Record receipt confirmed, Plan follow-up, Remind) were missing from every working case. Their gate was `{field: "@self.archived", op: "eq", value: null}`.

A live case answered 24 `@self` keys and none was `archived`; the key only appears once a case is archived. nextcloud-vue reads `undefined`, and its `eq` holds only for identical values or equal string forms: `undefined !== null` and `"undefined" !== "null"`, so the condition was false everywhere.

Fix: `op: "empty"` (covers missing, null and empty). Test it with the library's real evaluator over three rows: a working case (key absent), a null marker, an archived case, plus the old spelling as a control that must fail.

Side note: hydra's vendored manifest schema at that time (2.33.0) did not know `op: "empty"`, so gates 22/53 flagged it although the installed library schema (2.41.0) accepted it.

**How to apply:** never compare an optional `@self` metadata key with `eq null`; use `empty` / `notEmpty`.

Related: [[ncvue-header-actions-ignore-combined-conditions-and-show-while-pending]]
