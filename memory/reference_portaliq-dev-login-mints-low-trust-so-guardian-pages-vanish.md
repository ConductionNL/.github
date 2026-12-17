---
name: portaliq-dev-login-mints-low-trust-so-guardian-pages-vanish
description: "portaliq's devLogin hard-codes trust 'low'; learniq's guardian collections and actions declare minTrust substantial, so a dev-login guardian gets 3 near-empty pages instead of 14 and it looks like a regression; sign in through the DigiD stub instead"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

2026-10-03, first live look at the new learniq guardian site on :8090. Signed in with dev-login, the portal served 3 pages instead of 14, one block on the overview, no collections, no actions, no child switcher. The deployed manifest was correct.

- `SessionController::devLogin()` mints `trust: 'low'` with no parameter to change it. Only an OIDC broker maps LoA/ACR to `substantial` (the DigiD stub's `ACR_SUBSTANTIAL` does).
- Every guardian entry declares `'minTrust' => 'substantial'` by design (a minor's grades and absences). `PortalContributionRegistry::filterByTrust()` drops them, then every block naming a missing collection or action is dropped, `records` is dropped, and a page whose blocks are all gone is dropped. What survives is exactly the blocks that name no collection.
- The trainer and assessor sign in via eHerkenning, invitation or a Nextcloud account and land at `low`, so their reads were deliberately kept at `low`.
- Also on this instance: dev-login can be off entirely (404), and repeated sign-ins trip brute-force protection, which a naive helper reports as "dev-login must be enabled".

**How to apply:** check the session's trust before calling a portal page set broken. Use the DigiD stub (the e2e starts its own on :4180) or portaliq's `nextcloud` mode, not dev-login, for any audience whose data declares `minTrust` above low.

Related: [[portaliq-external-portal]] [[local-e2e-failures-were-my-own-throttle]] [[portal-design-programme]]

Addendum (c16bbb9a, about 2026-10-08): a real DigiD/eHerkenning issuer configured with only `{issuer, clientId}` (as learniq's `docs/installation.md` first said) also gives trust `low`: 0 guardian collections, 403 on reporting absent, overview with news only. Add `"loaClaim":"acr","loaMap":{"urn:etoegang:core:assurance-class:loa3":"substantial","urn:etoegang:core:assurance-class:loa2":"low"}`; docs fixed by learniq #1864.
