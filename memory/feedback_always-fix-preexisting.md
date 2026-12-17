---
name: always-fix-preexisting
description: "When a quality gate or hydra-gate fails on a \"pre-existing\" condition, FIX IT during the current task — don't just attribute it and move on."
metadata:
  node_type: memory
  type: feedback
  originSessionId: c0de378c-c133-476c-a2d7-7c3f8e7000f4
  hub: hub_history
  visibility: public
---

Always fix pre-existing problems encountered during any task. Hydra gate failures, PHPCS/PHPMD/PHPStan red, composer-audit CVEs, test warnings, conflict markers — if I notice it, I fix it in the same batch. "Pre-existing on development" is not a permission to leave it.

**Why:** User said this 2026-06-08 after seeing every batch report attribute the same 4–6 gate failures (DunningController IDOR, FiscalPeriodService/QuotaService orphan-auth, PortalAuthController semantic-auth, admin-settings spec.md conflict marker, symfony/yaml CVEs) as "not introduced by this slice." The exclusion pattern is exhaustively documented in CLAUDE.md ("Pre-existing issues: Always fix pre-existing quality issues (PHPCS, PHPMD, PHPStan, test warnings) when encountered during a task — don't leave them for later"), but the agent fan-out prompts weren't passing it through.

**How to apply:**
- Every Agent prompt spawned for build-locally work must include: "When you encounter pre-existing hydra-gate or quality failures, FIX them in the same batch. Do not leave them as out-of-scope. CLAUDE.md mandates this."
- When an agent reports a "pre-existing failure that we did not introduce," push back: spawn a follow-up or send a SendMessage asking it to fix the listed items in a separate commit on the same branch before merging.
- Common offenders to expect and fix on sight: DunningController.php IDOR (6 methods), FiscalPeriodService/QuotaService orphan-auth, PortalAuthController::extendSession semantic-auth mismatch, admin-settings spec.md conflict marker, composer-audit symfony/yaml + twig CVEs.
- Trade-off: doing this in-batch can balloon a small task. If the pre-existing fix is large/risky, the agent should split it into a separate commit on the same merge so blame stays clean — but it MUST land alongside the build, not be deferred.
