---
name: magicmapper-rbac-arg-bug
description: OR MagicMapper::getResolvedRegisterAndSchema passed stale 4/5-positional args to find() → TypeError 500 on files-attached endpoint
metadata:
  node_type: memory
  type: project
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: or-gotchas
  visibility: public
---

openregister `lib/Db/MagicMapper.php::getResolvedRegisterAndSchema()` called `registerMapper->find((int)$x, null, true, false)` and `schemaMapper->find((int)$x, [], null, true, false)` — stale signatures. Current sigs: `RegisterMapper::find(id, bool $_rbac=true, bool $_multitenancy=true)` and `SchemaMapper::find(id, ?array $_extend=[], bool $_rbac=true, bool $_multitenancy=true)`. Passing `null` for the bool `$_rbac` threw `TypeError: Argument #2 ($_rbac) must be of type bool, null given` → **500 on the files-attached-to-object endpoint** `POST /api/objects/{reg}/{schema}/{id}/files`.

**Fix (2026-06-27):** named args `find(id: (int)$x, _rbac: false, _multitenancy: false)` (canonical internal-resolution pattern, matches ObjectsController:851, LogService, MigrationService). Unblocks OpenBuild app-icon upload AND the files widget (feature H — drop files on a pet). The files endpoint wants JSON `{name, content}` (raw string), NOT multipart `file`.

Pre-existing bug fixed during pet-store build; commit to openregister. [[or-objectservice-api]]
