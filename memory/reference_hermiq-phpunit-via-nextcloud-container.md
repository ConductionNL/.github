---
name: hermiq-phpunit-via-nextcloud-container
description: "Run hermiq PHP tests/phpcs in a worktree — local PHP is 8.2, use the nextcloud:34 container (PHP 8.4)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 697f3ca4-57d0-421c-9de3-1291eca2eea4
  modified: 2026-08-03T16:37:23.337Z
  hub: dev-environment
  visibility: public
---

hermiq requires **PHP ≥ 8.3** but local WSL PHP is **8.2.22** — `composer install` succeeds but `vendor/bin/phpunit`/`phpcs` die on `platform_check.php` ("requires PHP >= 8.3.0"). The `nextcloud` dev container runs **PHP 8.4.22**, which satisfies it.

Run a worktree's PHP tooling in a throwaway container from that image (worktree isn't bind-mounted, so mount it):

```
docker run --rm -v "$WT":/app -w /app nextcloud:34.0.0-apache php vendor/bin/phpunit tests/Unit
docker run --rm -v "$WT":/app -w /app nextcloud:34.0.0-apache php vendor/bin/phpcs --standard=phpcs.xml lib/Controller/X.php
```

First `composer install --no-interaction --no-progress` in the worktree (ignore the phpcs `installed_paths` warning + the Doctrine-stub psr-4 notices — benign). `vendor/` is gitignored.

## ⚠️🔥🔥🔥 CORRECTED 2026-08-03 — a SYMLINKED `vendor/` tests the WRONG TREE

**Never satisfy a worktree's missing `vendor/` with a symlink to the main checkout, and do NOT
mount the main checkout's vendor into the container** (`-v <main>/vendor:/app/vendor`). I had
that exact recipe recorded here and it is **green-but-dead**.

🔑 Composer's classmap derives `$baseDir` from `__DIR__`, and **PHP resolves symlinks** — so
`OCA\<App>\` loads from the **MAIN CHECKOUT's `lib/`**, not the worktree's. Your tests never
touch the code you changed.

🔑🔥 **The tell is the absence of a tell**: softwarecatalog's worktree run and its *pristine
control* both reported an identical `480 tests / 1564 assertions / 0 failures` — which reads as
perfect "no regression" evidence and was actually **both runs measuring the same third tree**.
Replacing the symlink with a **real copy** immediately surfaced **2 genuine TypeErrors** the
change had introduced.

⚠️ `docker run -v .../vendor:/app/vendor` does **NOT** fix this — the symlink inside the tree is
still what resolves. **Copy `vendor/` in, or run `composer install` in the worktree.**

⚠️ Static analysers (psalm/phpstan/phpmd) are **unaffected** — they read `lib/` by path — so a
green analyser run tells you nothing about whether PHPUnit measured the right tree.

See also [[shared-e2e-job-never-succeeded-and-irepairstep-rbac]] — same family: two
runs agreeing is only evidence if they could have disagreed.

- 🔥 **phpcs.xml scopes to `<file>lib</file>` only** — tests are NOT linted. The committed test files carry ~31 "named-parameter" sniff "errors" (assertSame/createMock positional); that rule is real but only enforced on `lib/`. Don't chase test-file phpcs findings; DO run phpcbf on lib/ files (parameter-name alignment breaks when you add a constructor arg — auto-fixable).
- Full suite is fast (~1s, ~1100 tests). Mock OR objects with `new OCA\OpenRegister\Db\ObjectEntity()` + `->setObject([...])` / `->setUuid(...)`; mock `OCA\OpenRegister\Service\ObjectService`. Don't over-constrain `->method('find')->with(...)` — `find(id:,register:,schema:)` named args can mismatch PHPUnit positional `with()`; use bare `->willReturn($entity)`.
