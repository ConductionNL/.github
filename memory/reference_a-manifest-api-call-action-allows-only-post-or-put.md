---
name: a-manifest-api-call-action-allows-only-post-or-put
description: "A manifest api-call action accepts only POST or PUT (Ajv rejects GET); a download or export GET must be a navigate action"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq PR #920 (ItemBankDetail QTI export), 2026-09-26: the merged-manifest Ajv validation rejected `method: "GET"` on an `api-call` action. For a GET (file download, export) use a `navigate` action pointing at the URL instead.

**How to apply:** run the merged-manifest validation (`check:manifest`) after adding actions; do not model reads as api-call.
