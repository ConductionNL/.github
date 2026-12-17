---
name: a-symlinked-vendor-dir-tests-the-other-checkout
description: "Symlinking vendor/ into a worktree makes PHPUnit load the app's classes from the MAIN checkout, so with-fix and without-fix runs agree and prove nothing."
metadata:
  node_type: memory
  type: reference
  originSessionId: 14950059-ee3a-4cc5-9545-e85698e9eb4f
  modified: 2026-08-31T05:40:30.048Z
  hub: hub_ci-local-verdicts
  visibility: public
---

A git worktree has no `vendor/`. Symlinking the main checkout's `vendor/` in is the
fast way to get PHPUnit running. It also makes every test measure the wrong code.

`vendor/composer/autoload_psr4.php` in that directory maps the app's own namespace
(`OCA\OpenRegister\` → `lib/`) to a path **relative to the main checkout**. So the
worktree's `lib/` is never loaded. On 2026-08-31 I ran a test three times — with a
fix, with the fix reverted, and restored — and got `OK (16 tests)` every time. The
change under test was never executed.

**The tell** is in the stack trace, not the result: a failure pointed at
`apps-extra/openregister/lib/...` while I was editing
`gate19-worktrees/or-dmn-aliases/lib/...`. Green runs show no path at all, which is
why the two passing runs looked like agreement rather than a broken harness.

🔑 **Fix**: copy `vendor/` (not symlink) and `composer dump-autoload` in the worktree.

🔑 **Confirm before trusting any assertion**:
```
php -r 'require "vendor/autoload.php";
  echo (new ReflectionClass("OCA\\Foo\\Bar"))->getFileName(), "\n";'
```
It must print the worktree path.

This is [[would-the-instrument-say-the-same-thing-if-it-were-broken]] in its purest
form: the revert-and-rerun check is the right instinct, and it certified a harness
that could not see the file either way. See also
[[i-measured-the-wrong-version-three-times]].
