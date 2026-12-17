---
name: build-on-nextcloud-security-not-our-own
description: "Ruben: trust Nextcloud's security capabilities more than our own; build explicitly on Nextcloud auth, sessions, CSRF, groups, sharing, ICrypto, ICredentialsManager and IThrottler, and never add a parallel mechanism"
metadata:
  node_type: memory
  type: feedback
  hub: hub_platform
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-11T10:33:42.713Z
  visibility: public
---

Ruben, 2026-11-11: "trust Nextcloud's security capabilities more than our own", so we build explicitly on top of Nextcloud's security instead of developing our own.

**Why:** Nextcloud's security layer is reviewed and hardened by a far larger community than ours. Every mechanism we write ourselves is extra code to maintain and an extra surface to get wrong. The same reasoning drives the stack choice: Nextcloud as the framework means no separate authorisation, notification or other sidecar components (see the docs/sig approach section).

**How to apply:**
- For a security fix or new feature, use the Nextcloud primitive where one exists:
  - IUserSession, IGroupManager and sharing for identity and access;
  - controller attributes and the CSRF middleware;
  - ICrypto and ICredentialsManager for secrets;
  - IThrottler and brute-force protection;
  - IClientService for outbound HTTP.
- When our own code duplicates a Nextcloud capability, replacing it with the Nextcloud one is the preferred fix.
- What we add on top (schema- and register-level RBAC, organisation multitenancy, the audit trail) builds on Nextcloud identities and groups, never on a parallel user store.
- Public docs say this explicitly: docs/sig/security.md and the approach section.

Related: [[hosted-ci-down-until-december-2026]]
