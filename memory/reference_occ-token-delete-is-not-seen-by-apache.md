---
name: occ-token-delete-is-not-seen-by-apache
description: occ user:auth-tokens:delete leaves Apache's token cache warm, so a deleted app password keeps answering 200; revoke through the web endpoint in live tests
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

2026-10-04, keepiq gaps PR2 live test. Deleting every app password of admin with `occ user:auth-tokens:delete admin <id>` changed nothing for requests: the deleted password still got 200 from Apache, so the "revoked app password signs out" flow never triggered and the live test looked like a product bug.

The CLI clears its own cache, not the web server's. Revoking through Nextcloud's own endpoint, in the Apache process, works at once: `DELETE /ocs/v2.php/core/apppassword` with the password itself as Basic auth gave 200, and the next request 401.

**How to apply:** to simulate a revoked app password live, revoke it through the web (that endpoint, or the security settings page), never with occ. Related: [[the-instrument-answers-about-something-adjacent]].
