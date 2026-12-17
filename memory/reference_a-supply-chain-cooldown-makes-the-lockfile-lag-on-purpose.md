---
name: a-supply-chain-cooldown-makes-the-lockfile-lag-on-purpose
description: "`.npmrc min-release-age` (npm 11+) makes the lock DELIBERATELY lag the registry; npm 10 ignores the setting, wants the newer version, and reports the good lock as out of sync — 'Missing: vite@8.2.2 from lock file'. Regenerating the lock silently disables the cooldown."
metadata:
  node_type: memory
  type: reference
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-20T21:08:46.142Z
  hub: hub_build-deps-e2e
  visibility: public
---

Conduction apps ship `.npmrc` with **`min-release-age=2`** — npm will not
install a package published less than 2 days ago, so a compromised release has
a window to be pulled before it reaches the repo. **npm 11+ ONLY**; on npm 10
the setting does not exist and is silently inert.

Consequence: **the lockfile is deliberately BEHIND the registry.** Any tool
that ignores the cooldown resolves a newer version, does not find it in the
lock, and reports the lock as corrupt:

    npm error code EUSAGE
    npm error `npm ci` can only install packages when your package.json and
    npm error package-lock.json ... are in sync.
    npm error Missing: vite@8.2.2 from lock file

**MEASURED 2026-08-20:** `vite@8.2.2` published **04:14Z**; cooldown 2 days;
four apps' releases (launchpad, portaliq, openbuild, doriath) failed from
20:02Z. `npm ci --dry-run` on the SAME commit under **npm 11** → exit 0, "added
1416 packages". The lock was fine the whole time.

🔑 **`setup-node` installs the npm BUNDLED with the Node it selects** — Node 22
bundles npm 10 — regardless of `engines.npm: ^11.0.0` in package.json. That is
the entire bug. Fix = honour `engines.npm` after setup-node
(`npm i -g "npm@$RANGE"`); a repo declaring none keeps the bundled npm, so the
step is a no-op elsewhere. Shipped in `.github` release.yml (PR #525).

⚠️ **The error text names the lock, so the obvious fix is to regenerate it —
and that is the WRONG fix.** `npm install` under npm 10 writes a lock with the
inside-cooldown version in it, which **silently disables the supply-chain
policy** and looks like a successful repair. It also only holds until the next
package publishes inside the window.

⚠️ **It is TIME-DEPENDENT, so it looks like flake.** The same commit passes
before a dependency publishes and fails after. launchpad and openbuild's Code
Quality passed at 11:10 and their releases failed at 20:02 on unchanged code.
A green run yesterday says nothing.

🔑 **Diagnose by running the failing command under the npm the repo ASKS for.**
Local success + CI failure on one commit ⇒ diff the TOOLCHAIN, not the code —
same shape as [[ci-pinned-a-dependency-the-app-is-not-built-on]] and
[[npm10-cannot-ci-an-npm11-lock-and-setup-node-ships-npm10]].

Related: [[stale-node-modules-green-build-broken-app]].

**Same root, other symptom (2026-10-29, SIG lane L3):** the local shell's
Node 22 also ships npm 10.8.2. `npm audit fix --package-lock-only` under it
**could not move `fast-uri` 3.1.7 → 3.1.9** in openregister (fix "available",
nothing changed, also not with `npm update fast-uri`); `npx -y npm@11.21.1
audit fix --omit=dev --package-lock-only` moved it at once and the audit went
to 0. 🔑 Do every lockfile edit in these repos with `npx -y npm@11 …`, not the
bare `npm`.
