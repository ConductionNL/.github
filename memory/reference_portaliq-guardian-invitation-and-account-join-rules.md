---
name: portaliq-guardian-invitation-and-account-join-rules
description: "How learniq invites a guardian into portaliq (mail link or letter code, single redeem at substantial trust) and the security rules for joining or moving an existing account, from the 2026-10-05..09 reviews"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Merged portaliq #1191, learniq #1738/#1739 (5-6 Oct 2026); join fix portaliq #1421 (9 Oct); provisioning portaliq #1381.

- **Flow:** learniq dispatches `PortalAccountInvitationRequestedEvent` (channel `mail` or `letter`, no secret in it); portaliq mails via `PortalIdentityMailer`; the site redeems once via `POST /portal/api/identity/invitation/redeem` with a bearer session at substantial or higher. Secret is 7-day, single use; a letter code like `ABCD-EFGH-2345` is stored as a keyed hash; the invite occ command prints it with `--letter`.
- **Review lesson:** joining a waiting account on "confirm email" let an attacker take a parent's children. Join only when the bearer's `subjectRef` is the confirming account's own, same organisation, substantial or higher; claims run under `ClaimLock` with a re-read; audience must match.
- **Signed in before invited (#1421):** a parent who used DigiD first had a `client`-audience account and the audience check refused the join. Now a redeem may move an unbound account (own identityRef, empty `provisionedBy`, no claims, substantial+, same org) to the invitation's audience. Coordinator decisions after a security review (not Ruben's): only the mailed link moves an audience, never the letter code; a notice mail goes to the invited address; allow-list `unboundAudiences` (default `['parent']`, never `supplier`); reissued session gets `roles=[<audience>:read]`; an `audience` audit row. The invitation secret is a bearer secret not bound to the invitee.
- **Provisioning from apps (#1381):** the provision event takes optional `nextcloudUid` and `portal`; `NextcloudAccountProvisioner` writes an active account, server side only, idempotent; refuses `conflict` (uid in another org/audience, or same email live in the org) or `not_active` (closed). learniq `ExamplePortalAccountGrants` uses it on example-set load once the portal's organisation is set.
- **Open then:** any signed-in Nextcloud user could read portal accounts' email, claims and old token hashes; login CSRF (a link with someone else's session token is accepted); a guardian with no email cannot be invited.

Related: [[portaliq-read-state-while-integriq-sends-relaystate]]
