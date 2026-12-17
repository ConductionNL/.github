---
name: php-session-gc-shorter-than-nextcloud-session-signs-users-out
description: "A Nextcloud container with PHP session.gc_maxlifetime 1440 (the php default) signs users out mid-session when other traffic triggers session GC; set it to 86400 to match Nextcloud's session_lifetime (demo film, 24 Nov 2026)."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

On the demo stack :8076 (livepass-launchpad-nextcloud-1), takes n4, n5 and n10 of the demo film lost pieter's Nextcloud session mid-scene. Apache showed a 303 to /login with no logout, token change or restart. PHP sessions were files with `session.gc_maxlifetime=1440`, while Nextcloud's session_lifetime defaults to 24 h. Garbage collection triggered by other lanes' requests removed the session. After I set `session.gc_maxlifetime=86400` (zz-session-lifetime.ini plus apachectl graceful), the Deck scene re-recorded with no sign-out.

**How to apply:**
- Any Nextcloud container used for long browser runs (films, e2e) gets `session.gc_maxlifetime >= session_lifetime`.
- The setting lives in the container, so set it again after a rebuild.
- Keep the recorder's RELOGIN check as a backstop. Parallel logins as the same user are a separate cause: [[a-parallel-login-as-the-film-user-ends-the-takes-session]].
