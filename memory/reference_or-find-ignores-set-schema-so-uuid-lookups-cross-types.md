---
name: or-find-ignores-set-schema-so-uuid-lookups-cross-types
description: "OpenRegister's ObjectService::find() ignores setRegister()/setSchema(); without register/schema arguments it matches id, uuid, slug or uri across every schema, so a uuid lookup can return an object of another type"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

OpenRegister `ObjectService::find($id)` is scoped only by its `register`/`schema` ARGUMENTS (callFindScope), never by the state set through `setRegister()`/`setSchema()`. Without them `MagicMapper::find()` searches every magic table by id, uuid, slug or uri; with a schema it retries a uuid miss WITHOUT the schema. So passing the schema is not enough either: check the returned entity's `getSchema()`.

Found 3 Nov 2026 (RW120 on shillinq #2212): SupplierInvoicePayGuard read "the AP transaction" by a uuid from the saved body, and any paid object of the organisation (a paid AR invoice by slug, another invoice's AP transaction) satisfied it. The same affects shillinq `ObjectIdentifier::findOne` (~50 callers), whose docblock assumed the setters scope find(); root-cause fix in #2213 (pass `getCurrentRegisterEntity()`/`getCurrentSchemaEntity()` and refuse a wrong-schema answer).

**How to apply:** every uuid lookup that trusts the TYPE of what comes back passes register+schema to find() and checks the entity's schema (and, for a guard, binds the object to the record it guards). Test doubles must model find() this way; a double that honours setSchema() or filters on `id` hides the bug (see [[a-filter-on-a-non-property-matches-nothing]]).

Related: [[or-update-delete-unscoped-uuid-lookups]], [[a-filter-on-a-non-property-matches-nothing]]
