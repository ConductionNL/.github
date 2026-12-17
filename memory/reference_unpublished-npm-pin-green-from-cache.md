---
name: unpublished-npm-pin-green-from-cache
description: "The whole fleet pinned @conduction/nextcloud-vue@3.0.0-vue3.* after that line was UNPUBLISHED from npm — every npm job kept passing from the Actions cache, so the breakage was invisible for two days"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-05T13:27:43.349Z
  hub: hub_ci-stale-world
  visibility: public
---

## 2026-08-05 — 12+ repos pinned a version that no longer exists on npm

The nc-vue **Vue 3 line was RENUMBERED** `3.0.0-vue3.x` → `2.x.0-vue3.x`, and all six
`3.0.0-vue3.1` … `3.0.0-vue3.6` were **unpublished**. The fleet had just been bumped to
`3.0.0-vue3.6` for the a11y fix, so ~12–21 repos pinned a **permanently dead** version.

🔑🔥 **`npm ci` kept PASSING — from the GitHub Actions cache.** A warm cache serves a tarball the
registry no longer has. Every npm job (lint, build, E2E, Newman) was green on borrowed time; the
first repo to lose its cache (launchpad) died at `npm ci` and looked like a local E2E problem.
**A green `npm ci` is not evidence the pin resolves.** Prove it from a COLD cache.

## The unpublish signature

```
npm view <pkg> time --json     → "3.0.0-vue3.6": "2026-08-04T12:14:43.316Z"   # present
npm view <pkg> versions --json → 3.0.0 absent                                  # gone
npm view <pkg>@3.0.0-vue3.6    → E404
```

🔑 **`time` retains an unpublished version; `versions` drops it.** That asymmetry IS the
discriminator between "never published" and "published then withdrawn" — and they need opposite
responses.

⚠️ **npm NEVER permits an unpublished version number to be reused.** So the fix is never
"republish it" — it is always **repoint to a new number**.

## How I diagnosed it without guessing

1. `dist-tags` → `vue3: 2.2.0-vue3.3` (not a 3.0.0 at all).
2. `npm view <pkg>@2.2.0-vue3.3 gitHead` → `cd840ab`, and its publish time (13:22:35Z) was **4
   minutes after** the newest `feat/vue-3` commit. A renumber-and-republish, not a rollback.
3. `gh api repos/<o>/<r>/compare/<a11y-sha>...cd840ab` → **ahead=3, behind=0**, proving the
   replacement CONTAINS the a11y work rather than regressing it.

🔑 **Before repointing a pin, compare the two commits — `ahead/behind`, not version-number
intuition.** A lower version number here carried strictly newer content.

## Corollaries

- ⚠️ `npm ci` **cannot** update a lockfile — it installs *from* it and fails on a dead version.
  Repointing needs `npm install`, then commit both files. (I once instructed an agent wrongly here.)
- The fleet pins **exactly, no caret**, so nothing self-heals; every repo must be edited.
- ⚠️ A dist-tag can move **backwards in number and forwards in content**. Never infer content from
  the version string — see also [[ncvue-semrel-publish-and-manual-fallback]], where
  `latest` = `1.0.0-beta.3` is an old **Vue 2** build.

Same family as [[dead-gates]] — a check whose absence looks like its success. Here the cache was
the mechanism. See also [[dependency-bump-no-build-exercises]] (a bump no build
exercises is not verified).
