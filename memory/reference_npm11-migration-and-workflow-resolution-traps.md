---
name: npm11-migration-and-workflow-resolution-traps
description: "Moving the fleet to npm 11 — why npm 10 cannot install an npm-11 lock, why re-running a workflow does not pick up a merged shared workflow, and where app-level workflows hide"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-16T01:12:58.893Z
  hub: evergreen-refs
  visibility: public
---

🔴🔥🔥🔥 **NPM 10 CANNOT `npm ci` AN NPM-11 LOCKFILE.** It exits `EUSAGE`
with `Missing: <pkg> from lock file` — npm 11 records a slightly different
tree (it drops nested entries npm 10 expects). Consequence for a fleet move:
**the toolchain change must merge BEFORE the lockfile change**, or every app
PR is red for a reason that has nothing to do with its diff. I planned
apps-first and had to reverse it after measuring.

⚠️ The reverse direction is survivable but destructive: npm 10 `npm install`
on an npm-11 lock REWRITES it (172 packages pruned in nldesign), which reads
as a legitimate diff. See [[stale-node-modules-green-build-broken-app]].

🔑 **`npm ci` is the check that proves a regenerated lock is valid** — it
refuses when lock and manifest disagree. Iterate `npm install
--package-lock-only` to a FIXED POINT first: npm converges `dev`↔`devOptional`
over two passes, so one run is not proof of stability.
⚠️ `--package-lock-only` still runs the root `postinstall`; use
`--ignore-scripts` (openbuild's `patch-package` exits 127 without node_modules).

## Node/npm pairing, measured 2026-08-16

| Node | bundled npm |
|---|---|
| 22.23.2 (latest 22) | **10.9.8** |
| 24.19.0 | **11.17.0** |

So **no `node-version` in the 22 line can ever deliver npm 11.** npm 12.0.2
needs Node `^22.22.2 || ^24.15 || >=26` — tighter than the fleet's declared
`^22.14`, and it EBADENGINEs on a dev machine running 22.22.0. npm 11.19 needs
only `^20.17 || >=22.9`.

## 🔴🔥🔥 `gh run rerun` DOES NOT RE-RESOLVE `uses: …@main`

A re-run replays the workflow version resolved when the run was **created**.
After merging a change to a reusable workflow, every re-run still executes the
OLD one — measured: three rounds of re-runs all still ran Node 22/npm 10 after
the Node 24 change was on `main`. **Only a NEW run picks it up**; push a commit
(an empty one is fine) to trigger it.

## 🔴🔥🔥 A SHARED-WORKFLOW CHANGE LEAVES THE APP'S OWN WORKFLOWS BEHIND

`quality.yml` moved to Node 24 and 13 apps still failed, because each repo also
has its own workflows that run `npm ci`:
* `spec-validation.yml` — 8 apps, pinned Node 20
* `pull-request-lint-check.yaml` — 11 apps, **no `setup-node` AT ALL**, so it
  silently inherits the runner default (22). Hardest to spot: nothing in the
  file names a version, so nothing looks wrong.

⚠️ **Glob both `*.yml` AND `*.yaml`** — the lint-check workflow is `.yaml` and a
`.yml`-only sweep reported it as absent.
⚠️ **Grep for `run:` lines, not the bare word** — `l10n.yml`'s only `npm ci` is
inside a comment saying it needs none, and `api-test-coverage.yml`'s is
`npm install -g newman` (no lockfile). Both correctly need no change.

## Related traps hit the same night

🔴 **EVERY PR branch went stale within hours** — another workstream was landing
fixes in parallel, including the SAME cooldown change on two apps with different
comment wording. Merge `origin/development` into each branch before judging its
CI; procest's "new" PHPUnit failure was already fixed on development.
🔑 A PR that fails FEWER jobs than development is an improvement — compare
failing-job SETS as a **subset**, not for equality.

🔴 **Polling burned the 5000/hr GraphQL budget**; `gh pr checks` is GraphQL,
`gh api` is REST, and they have SEPARATE pools. When GraphQL hits 0, REST may
still have thousands. Make a poller record nothing on an empty response, so a
throttled call cannot be read as a settled verdict.

## The reverse, seen on openregister main (11 and 12 Dec 2026)
- **An npm 10 regeneration breaks `npm ci` under npm 11.** A dependency bump or an agent regenerated `package-lock.json` with npm 10, which dropped `glob`'s nested `minimatch@3.1.5`, `brace-expansion@1.1.22` and `balanced-match@1.0.2`. npm 11, which `engines.npm` asks for and CI runs, then refuses `npm ci` with `EUSAGE … Missing: minimatch@3.1.5 from lock file`. Every app whose CI builds openregister as an additional app aborts its E2E setup (launchpad runs 48748921494 and 48983638343).
- **It comes back.** Fixed in openregister#14749 on 11 Dec. The next day's dependabot bumps (#14767, #14768) and #15153 regenerated the lock with npm 10, and it broke again; fixed once more in #15225.
- **Checking with npm 10 lies.** `npm ci --dry-run` under npm 10 accepted the broken lock, so I first reported it fixed when it was not.

**How to apply:**
- Check a lock only with the npm version CI uses: `npx -y npm@11 ci --ignore-scripts --dry-run`.
- Regenerate it with `npx -y npm@11 install --package-lock-only --ignore-scripts`.
- The npm 11 diff is the three nested packages plus `dev` changing to `devOptional`; no versions change.
- The lasting fix is a lockfile-sync gate that runs under npm 11, or dependabot on npm 11. Related: [[a-supply-chain-cooldown-makes-the-lockfile-lag-on-purpose]].
