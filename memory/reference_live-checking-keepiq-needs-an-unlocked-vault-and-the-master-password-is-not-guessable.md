---
name: live-checking-keepiq-needs-an-unlocked-vault-and-the-master-password-is-not-guessable
description: "Every keepiq vault page redirects to /lock until the vault is unlocked, so a live check needs the admin master password; agents may not guess it or make test accounts, and resetting the suite destroys the vault contents."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-tests-and-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

7-8 Oct 2026 keepiq board checks (keepiq 0.3.4 on :8080, admin's suite created 1 Sep, 6 secrets):
- Without an unlocked vault every vault page and dialog redirects to `/lock`; only the lock screen, `/settings/admin/keepiq` and the public share/send/request pages can be checked.
- Unlock is client-side decryption of the private key (the only request is `GET /api/v1/suites`), so a wrong password gives "Wrong master password or decryption failed", not a server lockout.
- The permission classifier refused (a) trying other candidate passwords and (b) logging in with a second admin account made for the purpose. Both need Ruben's explicit OK.
- Revoking admin's suite and setting up a new vault loses the 6 existing secrets; do it only on Ruben's word (he did on 8 Oct; the new password is in the lane report only, never in boards or docs).
- Keepiq requires a master password of at least 12 characters (`master_password_min_length` clamped 12 to 20), so "admin" cannot be set.
- 8 Oct 2026, with Ruben's go-ahead, the coordinator first took a keepiq backup (restorable archive), then revoked admin's suite; the lane refused to act on a relayed "Ruben said yes", so the destructive step stays with the coordinator. The 12-character minimum is not stated on the setup screen.
**Why:** a lane lost a whole round on boards it could not verify.
**How to apply:** before dispatching a keepiq live-check lane, ask Ruben to unlock or reset the vault and say the password in the brief via the lane message, not in a file; if it is not available, tell the lane to stop and report instead of probing.

Related: [[hub_agent-orchestration]] [[a-users-permission-to-the-coordinator-does-not-transfer-to-a-lane]]
