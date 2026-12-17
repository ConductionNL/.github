---
name: openregister-documentextractor-returns-image-paths-not-bytes
description: "OpenRegister DocumentExtractor::extract(File) returns docx images as package paths, not bytes; a consumer needing image bytes must read them from the zip"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq #1216 (2026-09-28): `DocumentLessonReader` expected image data from OpenRegister's `DocumentExtractor::extract(File)`, but for docx it returns the images' package paths. It now reads the bytes from the zip itself (with DocxLessonReader's limits), then falls back to `DocxLessonReader`, then to flat text.
