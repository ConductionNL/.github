---
name: a-portal-request-has-no-user-so-il10n-follows-accept-language
description: "On a public portal request there is no Nextcloud user, so a leaf app's IL10N falls back to the browser's Accept-Language; setting Nextcloud's forceLanguage request parameter for the duration of the call makes it speak the portal's language"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  visibility: public
---

2026-10-03, portaliq `/site`: learniq's contributed menu labels arrived in English on a Dutch portal whenever the visitor's browser was English ("My child's absence excuses" next to Dutch site text). A leaf app's IL10N language resolves from a forced language, then the Nextcloud user, then `Accept-Language`, and a portal request has no Nextcloud user.

Fix (portaliq#1118), without changing the provider interface: every `getContribution()` call goes through `PortalProviderLocator::contributionOf()`, which runs it inside `ContributionLanguage::speak()`. That sets Nextcloud's own `forceLanguage` request parameter on the shared request for the call only and resets it in a `finally`. The L10N factory reads the parameter whenever an IL10N is resolved; a read-only probe in the NC 34 container showed core "Settings" becoming "Instellingen" and back. Language = the portal's declared locale that Accept-Language asks for, else its first locale; an instance-wide `force_language` still wins.

Limit: a provider that resolved its IL10N earlier in the same request keeps that language.

**How to apply:** any server-rendered text a public portal shows must be resolved under the portal's locale. Live checks of Dutch text should also run with an English browser (Playwright `locale`), or this class stays invisible.

Related: [[site-parity-programme]]

- Same root cause, audit trail (portaliq #1847, 31 Oct 2026): portal writes reach OpenRegister without a Nextcloud user, so the audit trail cannot name the author. portaliq stamps `editedBy`/`editedAt` on every portal write (`PlanActionFields::stamped()`), and `ActionHistory` replays `AuditTrailMapper::findChangesForObject` with those stamps.
