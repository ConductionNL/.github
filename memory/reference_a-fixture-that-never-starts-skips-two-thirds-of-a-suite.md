---
name: a-fixture-that-never-starts-skips-two-thirds-of-a-suite
description: "app-versions' e2e reported \"22 passed\" while 66 of 98 tests skipped because the forge fixture was never started in CI — the tally reads as a pass."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-19T07:39:14.265Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

**"22 passed" WAS TWO THIRDS OF THE SUITE NOT RUNNING.** Measured 2026-08-19,
the first time app-versions' E2E job executed at all:

```
7 failed · 3 flaky · 66 skipped · 22 passed
```

Ten spec files open with

```ts
test.skip(!(await fixtureAvailable(page)), 'forge fixture not running')
```

and nothing in CI ever started the fixture. The 66 skipped cover the CLI
commands, downgrade migration drift, the artifact cache, TOFU digest
recording, install faults and rate-limited forges — most of what the app does.

🔑 **READ THE WHOLE TALLY LINE.** `grep` for `passed` alone returned
`22 passed (14.5m)`, which reads as success; the job's own exit code 1 was the
only disagreement, and the failing step looked like it came *after* the tests.
Same family as [[cancelled-is-not-failed-and-red-bases]].

🔑 **THE SKIP REASON WAS TRUE AND STILL HID EVERYTHING.** "forge fixture not
running" was accurate — that is what makes this worse than a lie. Compare
REASONS *and counts*: a suite whose skip count is two thirds of its total has
not been run, whatever its reason says.

**The fixture was never the problem.** It is fully parameterised (`PORT`,
`PUBLIC_BASE`, `FORGE_FIXTURE_URL`). `bootstrap.sh` was: it assumes Nextcloud
in a container named `av-e2e` joined to the fixture over a Docker network,
while the shared `quality.yml` runs the PHP built-in server **on the runner**.

Fix: `tests/e2e/fixtures/forge/bootstrap-ci.sh`, hung off quality.yml's
existing **`playwright-seed-command`** input (cwd = Nextcloud server root,
non-zero exit fails the job). Things it must do that are easy to omit:

- **assert the layout first** — a wrong cwd leaves every path addressing
  nothing and the script still exits 0;
- **fail early if the process died**, not just on the 30s timeout, or a
  crash-on-boot hides behind a timeout;
- `PUBLIC_BASE=http://localhost:<port>` — the Docker hostname resolves to
  nothing on a runner, and that string is what the app *downloads from*;
- `occ config:system:set allow_local_remote_servers --value=true` — without it
  every fixture install fails as a network error rather than as a finding;
- **verify the APP can list versions through the fixture.** The specs probe
  `/health` from the *browser*, which says nothing about whether PHP's HTTP
  client may reach localhost — a separate permission with its own failure mode.

⚠️ Related quality.yml inputs that already exist and are easy to miss:
`playwright-seed-command` and `newman-seed-command` (both run after server
start, before the tests).

⚠️ **app-versions' E2E had never run in CI before 2026-08-19** — the app
directory must be named `app_versions` (underscore, matching `<id>`), not the
hyphenated repo name, or `occ app:enable` fails and every PHPUnit leg and the
E2E job die at install.
