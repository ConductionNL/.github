---
name: a-throttled-login-answers-a-right-and-a-wrong-password-alike
description: "While Nextcloud brute-force throttling is active, a correct and a wrong password both get the same fast 401, so a timing control proves nothing; the lockout banner is rendered client-side and curl never sees it"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: 741fa9c3-48b2-467d-ab04-59de3374f440.md
  visibility: public
---

2026-09-19, testing a temporary account on cloud.conduction.nl. I "proved" the credential dead by timing it against a deliberately wrong password (0.27 s vs 0.23 s, both 401) and called it a genuine rejection, not throttling. That control was worthless: my own earlier curl attempts had already tripped brute-force protection, and while it is active Nextcloud answers a right and a wrong password with the same fast 401.

Two more instrument faults in the same hour:
- The "Too many failed login attempts from your location. Try again in 30 seconds." notice is rendered client-side. curl's HTML never contains it, so a curl probe reported "throttle cleared" while the browser still showed the lockout.
- The notice persisted for minutes with no new attempts. Nextcloud still evaluates a login while the IP is flagged; one browser attempt then answered "Wrong login or password.", which is the real verdict (it is the same text for a nonexistent account). The account turned out to be spelled differently, see [[updating-apps-on-cloud-conduction-nl]].

**How to apply:** after a 401, stop retrying by script. Open the web login in the browser (the instrument that renders the banner), wait out any lockout, make ONE attempt, and read Nextcloud's own message. Ask Ruben for an app password or the exact account name rather than trying variants.

Related: [[the-instrument-answers-about-something-adjacent]] [[bruteforce-disable-flag-is-not-a-kill-switch]]
