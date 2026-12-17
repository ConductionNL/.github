---
name: or-annotation-placement-two-mechanisms
description: OR accepts x-openregister-* annotations via TWO mechanisms — hydrate() folds top-level keys by prefix; ANNOTATION_VOCABULARY gates elsewhere. Top-level placement is NOT presumptively a phantom.
metadata:
  node_type: memory
  type: reference
  originSessionId: f584e432-3024-4494-9693-cc738874b5f4
  hub: or-gotchas
  visibility: public
---

**Verified 2026-07-17 against `origin/development` — exact lines, re-checked twice.**

`openregister/lib/Db/Schema.php`:
- **fold block ≈ :1367-1401** — `$annotationsFolded = false` (:1370), `str_starts_with($key, 'x-openregister-')` (**:1372**), `$annotationsFolded = true` (:1374), `if ($annotationsFolded === true)` (:1401). Added for openregister#1520. A separate `x-schema-org` fold (ADR-048) follows at ~:1386-1395.
- **`private const ANNOTATION_VOCABULARY` = :2261**, **20 keys**; enforced at **:2107** (`in_array((string) $key, self::ANNOTATION_VOCABULARY, true)`).

`hydrate()` **folds top-level `x-openregister-*` blocks into `configuration`** by prefix. Separately `setConfiguration()` filters against the `ANNOTATION_VOCABULARY` whitelist and DROPS unlisted keys — deliberately, as an anti-phantom guard (a typo'd annotation must not round-trip and have its listener never fire).

⚠️ **Line numbers here have been misquoted twice** — once by me, once by an audit agent "correcting" me to `:1244-1250` / vocabulary at `:1984-2004` (both wrong; :1984 is writeOnly-paths validation). **Grep for the symbol, never trust a remembered line number** — including these.

🔥 **These are TWO mechanisms and they coexist.** Do NOT assume a top-level `x-openregister-*` placement is inert/phantom — an audit agent was briefed with exactly that wrong premise (mine) and correctly refused: *"hydrate folds top-level x-openregister-* into configuration, so opencatalogi's placement is supported — both dialects work. Not a defect; verify-first paid off."* Acting on the wrong premise would have "fixed" a working placement.

**Before calling any declared key a phantom, verify BOTH paths**: (a) is it folded by `hydrate()`? (b) is it in `ANNOTATION_VOCABULARY`? (c) does a real engine read it? Only (c)-absent is a true phantom (cf. `x-openregister-seed`: in the vocabulary, zero engines — while the working seed location is `x-openregister.seedData.objects` + an `info.version` bump, because `importFromJson()` early-returns before `importSeedData()`).

Related: [[orphaned-capability-defect-class]] · [[or-lifecycle-dialect-drift-silently-ignored]] · [[or-writeonly-render-boundary]]
