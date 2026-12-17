---
name: openregister-and-opencatalogi-store-certificates-revoked
description: "Since ~09-22 every opencatalogi/openregister beta upload fails HTTP 400 'certificate revoked'; the store still serves 2.1.16-beta / 2.1.33-beta while beta tags keep moving"
metadata:
  node_type: memory
  type: reference
  originSessionId: e41c3b4a-355a-4017-8780-efa9f001d0f0
  modified: 2026-10-01T06:20:02.708Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Found 2026-10-01 by a release lane, verified by the coordinator:

- Nextcloud 34.0.4's revocation list contains the app-store certificates of **openregister (serial 4930 / 0x1342)** and **opencatalogi (4926 / 0x133E)**. Neither installs from the store on a current Nextcloud (openregister#3718, open).
- Every opencatalogi beta release run fails (HTTP 400 "certificate revoked"); `v2.1.17-beta.*` TAGS exist but the store still serves `2.1.16-beta.20260920`. A green-looking tag is not a published release.
- New certificates were issued 08-17 (0x13C0, 0x13BF; app-certificate-requests #1137/#1136) but the repo secrets were last updated 08-10 / 08-03, so CI still signs with the revoked ones.
- Fix needs a HUMAN with the 08-17 private keys: update the signing secrets AND re-register the app on the store with the new certificate (the release workflow skips registration for already-registered apps). Store docs: a certificate change deletes that app's existing store releases — check first.

**How to apply:** before promising "it's in the store", check `https://apps.nextcloud.com/api/v1/apps.json` for the version, not the tag or the workflow conclusion. Related: [[hub_release-and-branch-protection]].

**RESOLVED for openregister on 2026-10-08:** a maintainer updated the repo signing secrets (10:07 UTC); the next beta release (2.1.36-beta.20261008103502) uploaded to the store without re-registering. Check opencatalogi separately.
