---
name: npm-fixavailable-can-propose-an-ancient-version
description: "npm audit's fixAvailable can name a version OLDER than the one installed — newman 6.2.2 -> '2.1.2' (published 2014); always check the release date before accepting"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-21T10:00:00.000Z
  hub: hub_build-deps-e2e
  visibility: public
---

🔴🔥 **`npm audit`'s `fixAvailable` can propose a DOWNGRADE, and `npm install`
will happily apply it.**

openbuild's whole critical+high set traced to one root, `newman`, with
`fixAvailable: newman@2.1.2 isSemVerMajor: true`. Installed: **6.2.2**. I ran
it and npm reported success — `newman: 2.1.2`.

**2.1.2 was published 2014-04-29.** `npm view newman dist-tags` → `latest:
6.2.2`. The old version "fixes" the advisories only by predating the ranges
they name. Accepting it would have silently swapped the integration-test runner
for a twelve-year-old one.

🔑 **Before accepting any `fixAvailable`, compare it against `npm view <pkg>
version`.** A "fix" that is numerically lower than what you have is a downgrade,
not a fix.

⚠️ Same shape seen twice more in one session:
- petstore: npm offered `@nextcloud/webpack-vue-config@4.0.0` as the fix for a
  crypto-browserify chain — a downgrade from the 7.0.4 in use.
- A root with no real fix looks identical to one with a fix, because
  `fixAvailable` is populated either way.

**When the latest version still carries the advisory, the honest outcome is to
say so, not to take the number npm offers.** newman 6.2.2 is latest and still
flagged; openbuild's findings have no fix today.

Related: [[validate-with-the-command-ci-actually-runs]], [[patterns]].
