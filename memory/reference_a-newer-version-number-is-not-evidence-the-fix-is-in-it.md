---
name: a-newer-version-number-is-not-evidence-the-fix-is-in-it
description: "planninq was pinned to 2.25.0, newer than most of the fleet and still missing the fix that landed in 2.25.1, so a sweep that skips \"looks current\" apps leaves broken ones behind."
metadata:
  node_type: memory
  type: reference
  originSessionId: fa07acd5-0910-477e-a459-50cf9da6b01f
  modified: 2026-08-31T02:53:11.098Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

Sweeping the fleet onto a fixed library, the tempting filter is "which apps are
on an old version?". That filter is wrong, and it fails **silently**.

Measured 2026-08-31, the Buildiq edit-button fix (`nextcloud-vue` #868) shipped
in **2.25.1**. Fleet state at that moment:

- 16 apps: already 2.25.1 (bumped by another session for unrelated reasons)
- thematiq 2.24.3, decidiq / buildiq 2.24.2 — obviously behind
- **planninq 2.25.0** — newer than a third of the fleet, and still broken.
  2.25.0 contains `useAppStatus('openbuild')`; only 2.25.1 has the fix.

A sweep sorted by "oldest first" reaches planninq last, and a sweep that skips
anything on a `2.25.x` reaches it never.

🔑 **Test for the FIX, not the version.** Unpack the pinned tarball and grep the
changed symbol:

```bash
npm pack <pkg>@<pinned> && tar -xzf *.tgz
grep -n "<the changed line>" package/src/.../file.js
```

🔑 Same move applies to the release you just cut: confirm the **published**
tarball carries your change before bumping 20 repos to it. Related:
[[never-predict-the-next-release-number-read-npm]] and
[[i-measured-the-wrong-version-three-times]].

⚠️ **Re-measure the fleet immediately before sweeping.** A survey taken hours
earlier said 20 apps needed the bump; by the time the release landed, other
sessions had already moved 16 of them, and two of my pilot PRs were redundant
and had to be closed. See
[[check-for-a-parallel-fix-before-building-one]].
