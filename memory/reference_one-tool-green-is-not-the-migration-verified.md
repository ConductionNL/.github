---
name: one-tool-green-is-not-the-migration-verified
description: "Removing hydra-gates' psr-4 prefix was verified against PHPUnit in both directions and shipped — psalm and phpstan resolve types differently and went red on three apps."
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-22T10:06:43.887Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

2026-08-22, .github#531 / #547 → hydra-gates v1.9.0.

The package declared `OCA\OpenRegister\Contract\` as runtime psr-4. That prefix
is **longer** than openregister's own `OCA\OpenRegister\` → `lib/`, PSR-4 is
longest-prefix-wins, and the package installs into every consumer's `vendor/` —
so whichever app's autoloader registered first defined OpenRegister's contract
**for the whole process**. Removing it was correct.

🔴🔥 **I VERIFIED IT AGAINST ONE TOOL AND CALLED THE MIGRATION MEASURED.** Four
apps got a guarded `interface_exists()` require in their test bootstrap, each
checked BOTH directions (prefix present → guard no-ops; prefix removed → guard
supplies). PHPUnit green everywhere. Shipped, tagged, rolled.

**Psalm and PHPStan never run the test bootstrap.** They resolve types through
the composer autoload map, so the guard is invisible to them:

| app | tool | errors on adoption |
|---|---|---|
| decidiq | psalm | **204** `UndefinedClass` |
| stackiq | psalm | **213** |
| shillinq | phpstan | 6 "unresolvable type" — a *different message* for the same cause |

🔑 **The seam a fix uses decides which tools it reaches.** A runtime require
fixes runtime. Static analysis needs a static seam: psalm `<stubs>`, phpstan
`scanDirectories` — never an autoload entry, which would satisfy the analyser by
recreating the exact defect being removed.

🔑 **I checked `tests/`, and the breakage was in `lib/`.** My survey asked "which
apps need this in their test bootstrap" and answered four. The real question was
"which apps *reference* the contract at all" — shillinq alone had **174** uses in
production code.

⚠️ shillinq's phpstan had been printing `… does not comply with psr-4 …
Skipping.` about its OWN stubs the whole time. The notice predated the change; the
vendored prefix was silently covering for it. **A warning that never mattered is
a warning that will.**

Also: the same cause wore three different error messages (psalm `UndefinedClass`,
phpstan `unresolvable type`, PHPUnit load-time fatal). I nearly dismissed
shillinq's as unrelated noise — what proved it was checking `development`, where
the same job passed.

Related: [[patterns]] (test doubles for classes you don't own),
[[hub_ci-lies]] (a check that did not run looks like one that passed).
