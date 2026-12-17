---
name: or-fileservice-needs-objectentity-not-string-id
description: "OR FileService addFile/getFiles/getFile need a resolved ObjectEntity (or numeric registerId), NOT a bare object-UUID string — a string id silently yields 502 on upload / empty listing / dead download"
metadata:
  node_type: memory
  type: reference
  originSessionId: 639d92bb-d19d-4ee2-b787-6797e2f3cc4c
  modified: 2026-07-30T20:14:18.528Z
  hub: or-gotchas
  visibility: public
---

Portaliq's portal file upload 502'd and downloads returned empty because `PortalFileWriter`/`PortalFileReader` passed a **bare object-UUID string** to OpenRegister's `FileService::addFile()` / `getFiles()` / `getFile()`.

🔑🔥 **OR's folder resolution takes its entity-input branch ONLY when handed a full `ObjectEntity`.** A bare string id + `registerId: null` falls to `createObjectFolderById(string, registerId: null)` and throws *"Failed to create file because no objectEntity or registerId given"* (upload 502); on the read side `getFiles`/`getFile` just return nothing (empty `_files`, dead download). Resolve the UUID first:
```php
$entity = $objectService->find(id: $id, register: $register, schema: $schema, _rbac: false, _multitenancy: false);
$fileService->addFile(objectEntity: $entity, fileName: ..., content: ..., _schema: $schema, _register: $register);
$fileService->getFiles(object: $entity);
$fileService->getFile(object: $entity, file: $fileId);
```
RBAC/tenant off because the Portaliq caller (trusted scoper) already re-verified per-subject ownership. Commit bac6606 (thread register/schema through `listFiles`/`streamFile` + both ContributionController callers).

⚠️ `OCA\OpenRegister\Db\ObjectEntityMapper` is **GONE** (now `MagicMapper`/`AbstractObjectMapper`) — don't copy OR's old SharesProvider that `new`s it; use `ObjectService::find()`. See [[or-objectservice-api]], [[or-gotchas]].
