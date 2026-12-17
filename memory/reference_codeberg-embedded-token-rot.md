---
name: codeberg-embedded-token-rot
description: "Some repos have stale Codeberg tokens embedded in their remote URL → push fails 'Credentials incorrect'; strip to plain URL so the git credential store (valid tokens) takes over"
metadata:
  node_type: memory
  type: reference
  originSessionId: 959611e3-074d-4242-a898-a33264dceec5
  hub: hub_git-safety
  visibility: public
---

2026-06-12 (petstore): `git push` failed with "Credentials are incorrect or have expired" because the remote URL had an old token baked in (`https://rubenvanderlinde:<hex>@codeberg.org/...`). `~/.git-credentials` (helper `store`) holds CURRENT tokens for several Codeberg identities (oauth2, rubenlinde, al-gorithm-con, x-access-token). Fix: `git remote set-url origin https://codeberg.org/Conduction/<repo>.git` — the credential helper then authenticates fine. Check other repos for embedded-token remotes when pushes start failing; sibling repos with clean URLs (pipelinq, openregister, …) were unaffected.
