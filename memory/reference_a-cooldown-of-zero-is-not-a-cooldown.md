---
name: a-cooldown-of-zero-is-not-a-cooldown
description: "The fleet's npm supply-chain cooldown was inert in 15 of 18 repos — min-release-age=0, no exclusion, and an engines.npm that admits an npm which does not implement the option at all"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-16T00:34:06.081Z
  hub: hub_build-deps-e2e
  visibility: public
---

Measured 2026-08-16 closing hydra gate-84 across the 18-app fleet.

## 🔴🔥🔥🔥 A COOLDOWN OF ZERO IS NOT A COOLDOWN

`min-release-age=0` was set in **nine** repos. It is fully inert while looking
configured, and several carried a comment describing a "24h supply-chain guard"
directly above it. Three more had `=1`, below the fleet minimum of 2. **The unit
is DAYS.**

🔑 A setting whose VALUE disables it reads exactly like a setting that is on.
Grep the value, not the key.

## 🔴🔥🔥🔥 THE OPTION DOES NOT EXIST IN npm 10 — SO THE WINDOW WAS READ BY NOTHING

`npm config get min-release-age` answers `undefined` on npm 10. Not rejected,
not warned about. Every repo declaring `engines.npm=^10.0.0` — **all 15 failing
repos** — had the cooldown read by nothing at all. Every Node 22 release bundles
npm 10, so "we're on Node 22" is not reassurance.

🔑 **Ask which TOOL VERSION implements the setting before believing the
setting.** A config key that the running tool has never heard of is silent.

## 🔴🔥🔥🔥 WITHOUT THE EXCLUSION THE COOLDOWN RESOLVES *BACKWARDS*, AND EXITS 0

Not a loud failure — a silent downgrade. Installing `@conduction/nextcloud-vue`
on release day under a cooldown with no `min-release-age-exclude[]=@conduction/*`
resolves an **old** version and exits 0.

🔑🔥 **A green install of months-old first-party code is worse than a red one,
because nothing distinguishes it from a correct install.** This was a live risk
to the fleet's `^2.3.0` migration — see [[stale-node-modules-green-build-broken-app]]
for the same "compiles clean, ships dead" shape.

## The method that made this tractable

The gate had been sitting in a "needs a triage decision" pile. It needed
**measuring**, not deciding:

1. Fetch the gate's **own** script and read its docstring — it stated the three
   required settings and why each alone is useless.
2. Run that script against **every** repo's `origin/development` tree locally →
   ground truth (15/18 failing) in seconds, without waiting for any CI.
   ⚠️ Base-run logs UNDERCOUNTED (10 repos) because gate-84 was new and older
   runs predate it.
3. Find the repos that **already pass** (opencatalogi, nldesign,
   softwarecatalog) and copy their exact config — the target state is then
   proven in production, not invented.
4. **Pilot one repo, wait for its npm-heavy checks** (`Frontend Build`,
   `Frontend Tests`, `Security (npm)`) before pushing the other 14.

🔑 Why the engines bump was safe to make fleet-wide: `npm ci` resolves from the
**lockfile** so a cooldown cannot affect CI installs, and no `.npmrc` in the
fleet sets `engine-strict`, so `EBADENGINE` stays a warning.

⚠️ `git worktree add` leaves a **stale registration** if you `rm -rf` the
directory: "missing but already registered worktree". `git worktree prune`
clears it. And in a worktree `.git` is a **FILE**, so `[ -d "$W/.git" ]` is
false for a perfectly good worktree.
