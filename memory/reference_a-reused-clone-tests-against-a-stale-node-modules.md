---
name: a-reused-clone-tests-against-a-stale-node-modules
description: "A resumed lane ran JS tests and build in a reused clone whose node_modules held nextcloud-vue 2.0.5 while the lock pinned 2.175.0, and called the failures inherited (5 Nov 2026); npm ci and check the installed version before any JS verdict"
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-runs-that-never-ran
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-05T08:49:10.347Z
  visibility: public
---

On 5 Nov 2026 a resumed lane (learniq + portaliq guardian page) reported portaliq `npm run build` exit 1 ("CnQrCode missing from nextcloud-vue 2.0.5") and a learniq widget-type test failure, and called both inherited and "local only". The lockfiles on development pinned 2.175.0 and 2.176.1. The clone's node_modules was stale, so every JS verdict from that run tested the wrong library.

**Why:** a session restart left clones on disk; the resumed lane reused them without `npm ci`. "Inherited" was checked against nothing: a failure that comes from the environment looks exactly like one that comes from development.

**How to apply:** before any JS test, lint or build verdict, run `rm -rf node_modules && npm ci` and print `node -p "require('<pkg>/package.json').version"` for the key libraries, and compare it with the lockfile. Call a failure inherited only after the same step fails on a clean development clone with its own `npm ci`. Related: [[a-green-suite-exits-1-without-a-coverage-driver]], [[the-instrument-answers-about-something-adjacent]].
