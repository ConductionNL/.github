---
name: composer-audit-reads-vendor-not-the-lock
description: "Plain `composer audit` audits the INSTALLED vendor tree; CI resolves from the lock, so the two disagree and the local one invents CVEs."
metadata:
  node_type: memory
  type: reference
  originSessionId: 0e3ac5d3-d7d5-4168-95d5-3efaa772b736
  modified: 2026-08-28T12:13:06.317Z
  hub: hub_ci-local-verdicts
  visibility: public
---

`composer audit` with no flags audits **what is installed in `vendor/`**.
`composer audit --locked` audits **`composer.lock`**. CI runs `composer
install` from the lock, so the lock is what its verdict describes.

## The 2026-08-28 near-miss

Local `composer audit` in `procest/` reported two advisories:

```
squizlabs/php_codesniffer  CVE-2026-67434  OS command injection (high)
phpcsstandards/phpcsutils  CVE-2026-65954  arbitrary code execution
```

`composer audit --locked` on the same checkout: **"No security vulnerability
advisories found."** The lock already pinned php_codesniffer 3.13.6 and
phpcsutils 1.2.3, both outside the affected ranges. The `vendor/` tree was
stale — docker-owned, so `composer update` could not rewrite it either
(`Failed to open stream: Permission denied`).

I nearly opened a PR "fixing" CVEs that were not there. The tell that saved
it: dossiq's `development` run passed Hydra Gates, so gate-4 was NOT failing
on the branch I was about to fix.

## Why the local one is the wrong instrument here

A dev container bind-mounts the app, so `vendor/` belongs to the container
user and drifts from the lock the moment anything is added or the image is
older than the branch. The bind mount makes `vendor/` a **local artefact of
this machine**, not a property of the code — so a verdict derived from it
says nothing about what CI, or anyone else, will see.

🔑 Any composer verdict you plan to act on must be `--locked`, or produced
in a clean checkout. Same shape as
[[a-scratch-dir-probe-omits-the-repo-config-that-decides-the-answer]]
and [[a-check-that-reads-the-source-cannot-see-the-artifact]]:
the tool ran, answered confidently, and described a different world.

🔑 Before fixing a gate failure, check whether the gate is failing on the
INTEGRATION branch too. If it is not, the local reproduction is suspect
before the code is.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]]
