---
name: spdx-in-docblock
description: PHP files in Conduction apps carry license/copyright via PHPDoc @author/@copyright/@license tags only; no SPDX-License-Identifier / SPDX-FileCopyrightText lines in file bodies. REUSE compliance comes from a repo-level REUSE.toml.
originSessionId: cc86d019-0937-49f8-9fec-36eab955e279
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
On PHP files, license and copyright metadata is expressed **only through PHPDoc tags** in the main file docblock:

```php
<?php

/**
 * Short Description
 *
 * Longer description sentence.
 *
 * @category Controller
 * @package  OCA\Decidesk\Controller
 *
 * @author    Conduction Development Team <info@conduction.nl>
 * @copyright 2026 Conduction B.V.
 * @license   EUPL-1.2 https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12
 *
 * @version GIT: <git-id>
 *
 * @link https://conduction.nl
 *
 * @spec openspec/changes/{change-name}/tasks.md#task-N
 */

declare(strict_types=1);
```

**Do NOT add:**
- `SPDX-FileCopyrightText: ...` lines (inside docblock or outside) — that duplicates `@copyright`.
- `SPDX-License-Identifier: ...` lines (inside docblock or outside) — that duplicates `@license`.
- `// SPDX-*` line comments before or after the docblock.

**Why:** `@copyright` + `@license` are the PHPDoc-native way to carry this metadata. Shipping SPDX lines alongside is redundant and ended up copy-pasted all over the codebase. PHPDoc tools read `@copyright`/`@license`; REUSE compliance is achieved at repo level via a `REUSE.toml` at the repo root (one rule: `paths = ["**/*.php"]` → `SPDX-License-Identifier = "EUPL-1.2"` → `SPDX-FileCopyrightText = "2026 Conduction B.V. <info@conduction.nl>"`), not by duplicating on every file.

**How to apply:** When touching any PHP file header, keep only the @-tags. If SPDX lines are already present (either inside docblock or as `//` comments), remove them. If a repo needs REUSE compliance, add `REUSE.toml` at the root — never per-file.

**Hydra gate update:** `scripts/run-quality.sh`'s `spdx-headers` gate greps for `SPDX-License-Identifier` per file. After this convention change, that gate needs to either (a) accept `@license` PHPDoc tag as equivalent, or (b) run `reuse lint` against the repo root so the REUSE.toml covers all files.

**Ruben changed this on 30 Nov 2026 (ADR-140 Decision, hydra#815, still in review on 14 Dec 2026).** PHP files carry BOTH the `// SPDX-License-Identifier: EUPL-1.2` line directly after `<?php` AND the `@license` / `@copyright` PHPDoc tags, plus `REUSE.toml`. He overruled the recommendation to keep PHPDoc only. So do not remove existing SPDX lines any more. gate-1 gets the line as a warning first (ConductionNL/.github#1005); nearly every file in the fleet lacked it on 1 Dec. Also decided: `appinfo/info.xml` declares `EUPL-1.2`, not `agpl`. See [[hydra-adrs-compacted-into-fifteen-thematic-adrs]].
