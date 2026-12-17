---
name: phpunit-hang-fix
description: Two infinite loops that cause PHPUnit to hang mid-suite in openregister — both fixed in PR #1278 commit 3161496f1
originSessionId: 409f6f80-714c-485c-a7ee-4ae6e864526d
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
openregister CI PHPUnit hung after ~4189 tests. Two independent infinite loops caused it, both pre-existing on beta.

**Hang 1 — `executionOrder="depends,defects"` in `phpunit.xml` / `phpunit-unit.xml`**
- PHPUnit 10.5 spins indefinitely on test reordering in a cache-less (fresh CI) environment.
- **Fix:** change to `executionOrder="default"`.

**Hang 2 — `TextExtractionService::chunkFixedSize()` infinite loop**
- When the remaining text tail is shorter than or equal to `$chunkOverlap`, `$offset += $chunkLength - $chunkOverlap` evaluates to 0 and the offset never advances.
- The old guard `if ($offset <= 0) { $offset = $chunkLength; }` only fired on *negative* offsets, so a 0-advance sat undetected.
- **Fix:** compute `$advance = $chunkLength - $chunkOverlap`; `break` when `$advance < 1`; else `$offset += $advance`.

**Why:** Both hangs sit mid-test-suite (4189 and 10246). CI ran 1h33m before manual cancel; total suite is ~13k tests, ~40s on a working build.

**How to apply:** Worth checking in other Conduction apps that copied PHPUnit 10.5 config from openregister — same `executionOrder="depends,defects"` line likely still present and latent.
