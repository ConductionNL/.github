---
name: two-npm-ci-runs-in-one-mount-collide-with-enotempty
description: "Each app mount under apps-extra can be used by one lane at a time; two simultaneous npm ci runs in the same node_modules fail with ENOTEMPTY and leave a broken tree."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- A launchpad lane's first `npm ci` on development failed with ENOTEMPTY because the coordinator's own `npm ci` ran in the same mount at the same time. It reran through heavy.sh once only its job touched the mount (npm ci 0, build 0).
- Lanes hand mounts back with a plain "<app> is free" message and park the mount on development (detached origin/development, ff only) with info.xml untouched; builders wait for it.
- A stray PID seen in the mount belonged to another lane's build, so check the PID's owner before killing.
**How to apply:** treat a mount as exclusive; run `npm ci` and the build through heavy.sh, and check nothing else is installing there first.
