---
name: a-bug-that-lives-between-two-components-passes-both-unit-tests
description: Two components each correct alone can be catastrophically wrong together, and every unit test stays green because neither test looks at the seam.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

🔴🔥 **A BUG THAT LIVES BETWEEN TWO COMPONENTS PASSES BOTH THEIR UNIT TESTS.**

buildiq, 2026-09-19. Every export ZIP was deleted minutes after it was created, while its job row still read **Succeeded** with a **Download ZIP** button.

- `ExportService::packageZip()` ended with `touch($zipPath, 1767225600)` — 2026-01-01, pinned "for reproducibility". Reasonable alone.
- `CleanupExpiredExports::run()` purges any ZIP where `time() - filemtime($zip) > 86400`. Reasonable alone.

Same directory (`sys_get_temp_dir()/buildiq-exports`), so every archive was **~22.5 million seconds past a 24 hour window the moment it was written**.

🔑 **`CleanupExpiredExportsTest` was green, and always had been, because it builds its own fixture files and sets their mtimes BY HAND.** A test that constructs its own inputs can never discover that the real producer constructs them differently. The seam is the one place neither side's tests look.

🔑 The fix is usually on the side whose value is *decorative*: the archive's byte-determinism comes from the ENTRY timestamps inside it, four other call sites. The `.zip` file's own mtime is filesystem metadata outside the archive bytes, so it bought nothing and cost the download. **Ask which side's value is actually load-bearing before changing either.**

🔑 The regression test asserts BOTH halves: a fresh archive is inside the window, AND its entries keep the single deterministic timestamp. Without the second assertion, "fix" the expiry by deleting determinism everywhere and the test still passes.

⚠️ The cleanup job's own docblock described expiring by the ExportJob's `downloadExpiresAt` — a field **nothing in the codebase ever writes**. A docblock describing the contract is not the contract; `git grep` the field before believing it.

Related: [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]], [[a-guard-with-a-full-test-suite-and-no-call-site]], [[a-double-that-adds-a-method-the-real-class-lacks-can-only-pass]].
