---
name: nextcloud-registration-app-as-the-portal-sign-up-door
description: "Nextcloud's Registration app (3.0.0 for NC 32 to 34, 3.1.0 needs NC 33+) is the sign-up door for portal residents: it puts new accounts in one group, cannot redirect after activation, forbids + in login names, and a plain new user can reach far more of cloud. than a resident should"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Read at tag v3.0.0 and tested live on :8080 and the :8196 rehearsal, 13 to 16 Oct 2026 (Zuiddrecht, portaliq #1546, #1552, #1555).

- **Config** (app config of `registration`): `registered_user_group` (one group, e.g. `inwoners`), email verification on by default (`disable_email_verification`), `admin_approval_required`, `allowed_domains` (+ `domains_is_blocklist`), `email_is_login`, `username_policy_regex`, `expire_days` (30). No captcha; each POST step is `AnonRateLimit(5, 300)`. Needs working SMTP. Form at `/apps/registration/`; it also adds a Register button to the login page.
- **No redirect after activation:** the last step logs in and goes to `linkToDefaultPageUrl()` (`redirect_url` never survives the mail link, then `core defaultpage` for everyone, then the user's `core`/`defaultapp`). Fix used: a `UserAddedEvent` listener that sets the new member's `core`/`defaultapp` to `portaliq`.
- **`+` in an address:** with `email_is_login` the address becomes the uid and Nextcloud forbids `+`; the tenant uses `email_is_login=no` with a username regex instead.
- **What a plain new user reaches on cloud.:** every app not limited to groups (Files, Talk, Mail, Deck), user enumeration in the share dialog, public links, no quota. `occ app:enable --groups=` limits all apps except protected ones (files, settings, dav, viewer, theming and other alwaysEnabled or prevent_group_restriction apps). Files cannot be group-limited.
- **portaliq's `email-link` sign-in must never open registration** (REQ-IWI-014): "Account aanmaken" only appears for an OIDC provider of kind `generic` or the `nextcloud` way in with a matching `residentGroup`.
- Local :8080 runs NC 35.0.1 RC1, outside 3.0.0's range; 3.1.0 was installed there.

Related: [[portaliq-resident-session-is-per-origin-so-one-host-serves-the-portal]] [[zuiddrecht-demo-environment]]
