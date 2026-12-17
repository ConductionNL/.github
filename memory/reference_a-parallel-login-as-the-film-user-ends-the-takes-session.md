---
name: a-parallel-login-as-the-film-user-ends-the-takes-session
description: "Other lanes signing in as pieter on :8076 while a demo-film take records can end the recorder's Nextcloud session mid-scene, so the take films the login page; RUN.lock does not prevent it (24 Nov 2026)."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

On 24 Nov 2026 take n5 of the demo film lost pieter's session in a 4-second window during scene 4 (Deck). Apache showed 303 to /login with no logout, no token change and no restart. At the same time lane allpix-dq's compdiff batch was signing in as pieter, from 00:07 to 00:19. RUN.lock only serialises stack changes, not logins, so it did not protect the take. Nextcloud rotates the remember-me tokens of the same user across parallel browsers.

**How to apply:**
- While a take records, no lane signs in as the film user. `~/sig-lanes/film-recording.sh` prints "recording" (exit 0) while a take holds RUN.lock.
- The recorder re-signs in on a lost session (`RELOGIN` in record.js), so a lost session is never filmed.
- Give measuring lanes their own users where possible.

Related: [[pkill-by-name-kills-other-sessions-runs]] [[two-agents-in-one-checkout-corrupt-each-others-runs]]
