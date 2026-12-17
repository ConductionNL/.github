---
name: git-checkout-a-path-in-a-submodule-worktree-silently-does-nothing
description: "In a submodule worktree, `git checkout -- <path>` warns 'ignoring broken ref' and changes nothing — a mutation check run that way reports the fix as unnecessary"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  visibility: public
---

Extends [[submodule-worktree-phantom-deletions]] with the sharper consequence: it is not only `git status` that lies, it is the command you use to UNDO a change while proving a test can fail.

Measured 2026-08-28 in a `git worktree` of the openregister submodule, while checking that a new regression test actually fails without its fix:

```
$ git checkout -- lib/Service/ObjectService.php     # intended: revert to HEAD
warning: ignoring broken ref lib/Service/ObjectService.php
$ phpunit --filter testABare…                        # "passes without the fix!"
OK (1 test, 3 assertions)
```

**The file was never reverted.** git resolved the path as a REF against a git dir that resolves to `.git/modules/<name>`, printed a warning that reads like noise, and exited 0. The test passed because it was still running against the FIXED file. The conclusion "my test cannot fail, so the fix is pointless" was one step from being acted on.

Redone with a plain file copy (`git show origin/development:<path> > /tmp/x && cp /tmp/x <path>`), the same test threw the exact production error.

🔑 **In a submodule worktree, revert by copying bytes, never by asking git.** And treat `warning: ignoring broken ref` as a hard stop — it means git did nothing at all.
🔑 A worktree of a submodule is also the wrong place to COMMIT from. Clone the module git dir instead — `git clone <repo>/.git/modules/<name> /tmp/x` is local, fast and behaves like a normal repository; then `git remote set-url origin <github url>`.

Related: [[a-worktree-that-never-checked-out-commits-deletions]], [[submodule-worktree-cross-wire]], [[would-the-instrument-say-the-same-thing-if-it-were-broken]].
