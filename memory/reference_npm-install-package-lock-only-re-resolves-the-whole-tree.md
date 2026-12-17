---
name: npm-install-package-lock-only-re-resolves-the-whole-tree
description: "Bumping one dependency with npm install --package-lock-only rewrites ~3000 lockfile lines and adds ~161 unrelated transitive packages, so a targeted fleet bump must edit the lockfile fields directly."
metadata:
  node_type: memory
  type: reference
  originSessionId: fa07acd5-0910-477e-a459-50cf9da6b01f
  modified: 2026-08-31T02:52:56.937Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

To move ONE dependency, `npm install <pkg>@<v> --package-lock-only` is the
obvious command and the wrong one. It re-resolves the **entire** tree against
today's registry, so it also lands every unrelated drift accumulated since the
lockfile was last written.

Measured 2026-08-31 on pipelinq (`@conduction/nextcloud-vue` 2.24.3 -> 2.25.1):

- **~3000 changed lines**, packages **1227 -> 1375**
- **161 packages added** (`@jsonjoy.com/*` via memfs, keyv/picomatch dedup
  churn), **14 removed**, none of it related to the bump

⚠️ **Not a tooling artifact.** npm 11 via `npx -y npm@11` produces the same
churn. And nvm's node 24 here has **no bundled npm at all**, so `nvm use 24`
silently leaves you on the system npm 10: check `npm --version`, not
`node --version`.

The fleet's own convention is a surgical bump: **+1/-1 in package.json, +4/-4 in
the lockfile** (pipelinq `34e8169e`).

🔑 **Surgical recipe.** Edit only `version`, `resolved`, `integrity`, the root's
declared range, and the package's `peerDependencies`. Guard it with:

1. **Refuse if the RUNTIME `dependencies` set changed** — that genuinely needs a
   real re-resolve.
2. **Peer ranges may legitimately move.** 2.24.4 widened `pinia` to
   `^2 || ^3 || ^4`. Copy the new peers in and re-check each peer the lock
   actually resolved against the new range (semver), rather than assuming a
   widening.
3. **Verify `integrity` against the published tarball bytes**, not just against
   `npm view`: `openssl dgst -sha512 -binary f.tgz | openssl base64 -A`.
4. **Then run `npm ci`.** That is the only proof the edited lockfile installs.

Preserve the file's indentation or the diff explodes:
[[jq-reformats-a-tab-indented-lockfile-end-to-end]].

⚠️ **`package.json` is usually NOT the gate.** Caret ranges already permit the
new patch, so `npm ci` installing the stale **lockfile pin** is what holds a
fleet back. A plain `npm install` on a dev machine picks the fix up on its own,
which is why a local checkout can look fixed while CI and the repo are not.
