---
name: or-object-file-attach-and-patch-contract
description: "Attaching a file to an OR object + setting a ref: POST /files takes JSON {name,content} (NOT multipart); update a single field with PATCH (PUT is full-replace and 400s on missing required props)"
metadata:
  node_type: memory
  type: reference
  originSessionId: d3e74d97-a55b-4745-8ca2-d3d12c5b585e
  hub: or-gotchas
  visibility: public
---

Attaching a text file (e.g. an SVG app icon) to an OpenRegister object and pointing a field at it — the contract verified live 2026-07-09 on :8080 while wiring the OpenBuild create-app wizard's icon picker:

**Upload — `POST /apps/openregister/api/objects/{register}/{schema}/{id}/files`** routes to `FilesController::create`, which reads **JSON** `{ name, content }` from the request body and writes `content` **verbatim** (no base64, no multipart). Sending `multipart/form-data` with a `file` part FAILS: first `{"error":"File name is required (use \"name\" or \"filename\")"}`, then (once a `name` field is added) `{"error":"File content is required"}` — the multipart file part is never read as content. There IS a separate multipart route `.../filesMultipart` → `createMultipart` (getUploadedFile('file'/'files')) if you truly have a binary upload, but for text just use `create` with `content`.

**Set the ref — use `PATCH`, not `PUT`.** `PUT .../objects/{register}/{schema}/{id}` (`objects#update`) is a **full-object replace**: a partial body like `{ icon: { ref } }` drops the schema-required props and 400s (`Validation failed … The required properties (slug, name) are missing`). `PATCH` (`objects#patch`, same URL) does a **partial merge** — `PATCH { icon: { ref: 'app-icon.svg' } }` sticks and preserves name/slug/etc. Routes also expose POST (`postPatch`) and DELETE on the same `{id}` URL.

OpenBuild's own `IconUploadSection.vue` (detail-page Icon tab) shipped BROKEN with both mistakes (multipart POST to `/files` + `PUT` full-replace) — fixed 2026-07-09 to JSON `create` + `PATCH`, same as the wizard's post-create `attachIcon`.

See [[or-object-roundtrip-save-gotchas]], [[openbuild-app-icon-serving-dark-route-shadow]].

Addendum (c16bbb9a, learniq #1433/#1435, about 2026-10-03): 20 learniq views sent partial objects with PUT (double marking, report-card transitions, rollover, substitution, timetable conflicts). A PUT that sends every required field gets no 400 and silently wipes the optional fields (CohortGradebookView lost comment, visibleFrom). OpenRegister's `patchObject` merges then calls the same `saveObject`, so PATCH keeps lifecycle guards and validation. A unit-js guard now flags `axios.put` and fetch PUT calls.
