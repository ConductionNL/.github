---
name: setup-wizard-and-form-rules-from-the-pipelinq-review
description: "Ruben's fleet-wide UX rules from his 2026-10-06 pipelinq beta review: example data loads per card, provisioning lives on the admin screen, missing dependencies block the wizard, never ask for base URLs, every reference is a picker with inline create"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Ruben reviewed pipelinq beta on cloud.conduction.nl on 2026-10-06 (37 points) and stated these as general rules, applied fleet-wide (16 apps got the wizard change):

- **Setup wizard:** no separate "load example data" step. Each example-data card has its own Load button that turns into a spinner while loading (nc-vue choice step with `loadAction`).
- **Provisioning** (register import, seed templates, config checks) never sits in the setup wizard; it belongs on the admin screen.
- **Dependencies:** if the environment does not qualify, the wizard shows that instead of its stages and refuses to go further.
- **Never ask for base URLs.** Detect what is there through OpenRegister / installed apps (is shillinq installed, is the xwiki integration there). Later decision (2026-10-08): CTI and Matomo keep their address field; shillinq is detected.
- **Forms:** start with name and description; give fields a real order; every reference to an existing thing (client, contact, group, assignee, product) is a dropdown, with create-new from the picker; Nextcloud-user fields list Nextcloud users (including yourself); timezone is always a dropdown; language is a language select prefilled with the instance language; use "VAT" not "BTW" in an English install and show percentages behind VAT classes.
- **Onboarding tour:** client first, then a contact on that client; saving the requested object advances the tour; Esc, the X and the dim pause it and keep the step (a paused tour stays hidden until "Continue"); restarting continues where you were.

**Why:** these were the root of most of the 37 findings; Ruben wants the same behaviour in every app, not per-app fixes.
**How to apply:** check any new setup wizard, admin page or create form against this list before shipping; an example-data or URL field in a wizard is a regression.

Related: [[ask-decisions-through-askuserquestion]] [[setup-wizard-modal-blocks-every-e2e-test]]
