---
name: vue3-apexcharts-proprietary-since-1-9
description: "vue3-apexcharts stopped being open source at 1.9.0 — proprietary dual-licence with a $2M revenue cap that forbids sublicensing, shipping inside EUPL-1.2 apps via nc-vue"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-01T09:25:46.514Z
  hub: hub_build-deps-e2e
  visibility: public
---

2026-08-01. Found by the CI-restoration agent on openbuild + launchpad.

## The licence change

**`vue3-apexcharts` ≤ 1.8.0 is MIT. 1.9.0+ is proprietary dual-licence:**

- free only under **$2M revenue**;
- **forbids "sublicensing under different terms"** — i.e. redistribution inside an
  **EUPL-1.2** app;
- requires a **paid OEM licence** for *"No-code dashboards / Embedded BI tools /
  White-labeled apps"* — which describes LaunchPad and OpenBuild almost verbatim.

⚠️ The core **`apexcharts@4.7.0` is still MIT** — only the Vue 3 *wrapper* changed. The
scanner reports it as `Custom: <image-url>`, **identical in shape to the benign `apexcharts`
misreport that is already whitelisted**. Whitelisting by symptom would have buried it.

## How the fleet got stuck on it

| nc-vue | pins |
|---|---|
| `2.1.0-vue3.7` | `vue3-apexcharts: ~1.10.0` ← proprietary |
| `2.1.0-vue3.13` | `vue3-apexcharts: ~1.8.0` ← MIT (fixed) |

🔑 **The nc-vue fix alone does not reach consumers.** openbuild and launchpad declare
`^2.1.0-vue3.7`, and **a caret does not move an already-resolved prerelease in a lockfile**
— so both kept resolving `1.10.0` long after the upstream pin landed. Verified from
`package-lock.json`, not `package.json`.

Consumers must bump the nc-vue version **exactly** (no caret — a caret is how this drifted)
and regenerate the lockfile, then verify the resolved version **from the lockfile**,
including nested copies.

## 🔴 The ABANDONED EARLY VUE 3 LINE (2.0.x) is still exposed

⚠️ **I first called 2.0.x "the Vue 2 line". Wrong**, and it matters. `2.0.7` declares
`peerDependencies.vue: ^3.5.0` and `@nextcloud/vue: ^9.0.0` — it is an **early Vue 3
release**, cut from `feat/vue-3` *before* that branch was given the `vue3` prerelease
channel.

**The real Vue 2 line (`1.0.0-beta.*`, `vue` peer `^2.7.0`) is NOT exposed:** it uses a
different package, `vue-apexcharts@^1.7.0`, which is MIT and whose latest release *is* 1.7.0
— it cannot float into anything proprietary.

`2.0.x` declares `vue3-apexcharts: ^1.8.0`; a caret floats the whole `1.x` range, so it
resolves **1.11.1** today. 🔑 `^1.8.0` was a *correct-looking* pin that silently became a
licence violation when upstream relicensed a later minor. **Only `~1.8.0` or exact is safe.**

### 🔴 …and 2.0.x has NO release path, structurally

- The whole 2.0.0–2.0.7 line was **hand-published**: no `release.yml` existed at `v2.0.7`, no
  GitHub release, no `gitHead` on 2.0.5/2.0.6, no npm attestations, no dist-tag on any 2.0.x.
- A `2.0.x` maintenance branch **cannot work**: semantic-release computes
  `EINVALIDNEXTVERSION … only versions within the range >=2.0.7 <1.0.0` — an **empty range**
  — because `main` carries **zero tags** so its computed version is 1.0.0.
- Fixing it means restructuring the channel topology (promote `main` to 2.x, or re-parent the
  `vue3` prerelease), or hand-publishing an unprovenanced tarball outside the OIDC Trusted
  Publisher path.

🔑 **The clean remedy needs no new release at all**: `2.1.0-vue3.13` already declares
`~1.8.0`, and since 2.0.x is *already Vue 3*, moving a consumer from `^2.0.x` to the `vue3`
channel is a **same-line version bump, not a framework migration**.

Fleet state (lockfile-verified, 2026-08-01):

| repo | resolved | note |
|---|---|---|
| openbuild, launchpad | 1.10.0 → **1.8.0** | fixed in PRs #74 / #21 |
| openconnector | 1.8.0 | on vue3.10 |
| **procest** (locks nc-vue 2.0.6), **decidesk** (2.0.5) | **1.11.1** | **unfixed** — and both are *already Vue 3* |
| all `1.0.0-beta.*` apps | absent | true Vue 2 line, uses MIT `vue-apexcharts` |

⚠️ Their `package.json` both say `^2.0.7` while the **lockfiles are behind** at 2.0.6/2.0.5 —
another reason to read the lockfile, never the manifest.

Same family as [[gridstack-dual-package-zero-width-items]] — a transitive dependency whose
real resolved version disagrees with what the manifest implies. See also
[[conduction-apps-eupl-license]], [[token-severity-calibration]].
