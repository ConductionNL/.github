---
name: login-inloggen-is-filled-primary-beside-the-sso-button
description: "Ruben, 22 Oct 2026: on the Nextcloud login page 'Inloggen' is a filled primary button, the same as 'Inloggen met uw gemeenteaccount', not the outlined secondary button thematiq drew beside SSO"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 2c393fa6-b083-4fcb-9985-382f4ff4fbd2.md
  harvest_run: 2026-11-04-0855
  visibility: public
---

thematiq drew "Inloggen" as an outlined secondary button whenever the SSO button was present, citing the board. Darkening its faded label did not satisfy Ruben: "Inloggen still doesnt look primarry inloggen met gemeente acount does".

Since thematiq #1369 (merged 26 Oct 2026) the outlined override is gone. Checked on :8080 `/login?clear=1` for Zuiddrecht: both buttons rgb(54,105,165) with white text, same hover. "Inloggen" stays without the arrow icon.

**Why:** an outlined button reads as not the main action, and to Ruben it looked disabled, even though the outline was deliberate.
**How to apply:** do not reintroduce a secondary treatment for the password button when SSO is on. When Ruben says a control "looks disabled" or "doesn't look primary", check whether the styling is deliberate before fixing only its colour. The session did not record a redraw of the login board, so it may still show the outline; check it under the board-follows-decision rule.

Related: [[the-drawn-boards-are-the-ui-canon]] [[primary-button-scope-repoints-color-main-text]]
