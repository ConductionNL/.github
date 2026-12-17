---
name: admin-merge-skips-ci-breaks-tests
description: "Admin-merging to development is APPROVED (human reviews at PR-to-beta) — but --admin skips CI, so run the affected checks myself first"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  modified: 2026-08-03T21:02:10.696Z
  hub: hub_git-safety
  visibility: public
---

**Admin-merging to `development` is explicitly approved** (2026-08-03). I do not need a
human approving review to merge a PR into `development` — the human is in the loop later,
at the PR from `development` to `beta`. `gh pr merge --squash --admin` is the normal path
when `development` requires a review I cannot self-give.

**This does NOT make `--admin` free.** It bypasses branch protection AND CI, so whatever CI
would have caught lands on `development` unnoticed.

**Why:** OR #1949 gated register/schema create/update/delete (new guard branches returning
403) but shipped without updating controller unit tests or phpstan annotations.
Admin-merging bypassed CI, so OpenRegister's `development` silently went red:
`RegistersControllerTest`/`SchemasControllerTest` expected 200/201 but got 403 (no
admin/manage mocked), plus 4 phpstan `InvalidTemplateParam` errors on the literal `403`
returns (JSONResponse generics are invariant — a literal `403` won't widen to `int`). The
next PR touching those files (#1951) inherited it and had to repair ~25 tests before its
own CI could pass.

**How to apply:** admin-merge to `development` freely, but FIRST either (a) let CI finish
and confirm green, or (b) when bypassing a still-running/blocked check, run the affected
suites myself. OR has container phpunit at
`docker exec -u www-data -w /var/www/html/custom_apps/openregister nextcloud vendor/bin/phpunit tests/Unit/Controller/XTest.php`.
If a guard adds a new status code (401/403), update the test mocks (mock an admin/manage
session — for SchemasController the container-resolved `IUserSession`/`IGroupManager`) AND
either fix the `@psalm-return` union or baseline it (`phpstan analyse <files>
--generate-baseline=/tmp/x.neon`, fix abs→relative paths, append).

🔑 **Count the JOBS, not the conclusions, before merging** — see [[dead-gates]]. On oc#1133
a bad workflow input caused a `startup_failure`, so Code Quality never ran; the PR showed
3 green ticks and looked covered. Fixing the input took it to 29 checks. A gate's absence
looks exactly like its success.

Never `--admin` a PR into `beta` or `main` — those are the human's review points. See
[[pr-merge-authority]], [[never-push-protected-branches]].
