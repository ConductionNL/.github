---
name: checker-work-goes-to-the-cgc-session
description: "Ruben 14 Nov 2026: changes to the Common Ground checker (Hugo's CommonGroundChecker) go through the separate session that builds on it in ~/cgc, not the fleet session"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 14 Nov 2026: "we have another session running that is building on hugo's commonground checker so that we should use that session."

**Why:** that session owns the checker's direction and its PRs to Hugo-ter-Doest/CommonGroundChecker. Fleet-side changes to Ruben's fork (`rubenvdlinde/CommonGroundChecker`, branch `scan/local-build`, used by the local scans) bypass it and drift from upstream. That happened with fork PRs #8 (complexity crash fix) and #9 (declared nl.vng layer).

**How to apply:**
- For a checker bug or feature found from the fleet, write a handoff note in ~/cgc/ (HANDOFF-<topic>.md) with the request, the format and any fork commits, then tell Ruben.
- Only patch the fork yourself when a local scan is blocked and cannot wait. Then still hand off.
- Format decisions follow that session too. On 14 Nov it ruled that the declared layer lives ONLY in `supports` (the `NL:` section is rejected by the reference publiccode parser), so the fleet followed. Validate publiccode.yml with `docker run --rm -v $PWD:/src:ro italia/publiccode-parser-go:latest -no-network /src/publiccode.yml`.
- The fleet side (apps' publiccode.yml and other files) stays with the fleet session.

Related: [[finish-apps-one-at-a-time-for-score-and-specs]]
