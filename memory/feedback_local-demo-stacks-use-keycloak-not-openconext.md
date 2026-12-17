---
name: local-demo-stacks-use-keycloak-not-openconext
description: "The local demo stacks (ConductionNL/zuiddrecht, ConductionNL/frankendesk) use Keycloak for SSO between their apps; OpenConext stays out of them for good"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 30 Nov 2026: "OpenConext should stay out of both zuiddrecht and lasuite local setup anyway. Let's use Keycloak instead so that we have SSO between the apps in the stack."

**Why:** the La Frankendesk blog puts OpenConext as a federation hub above Keycloak. A lane building the frankendesk demo listed it as "not included yet" (devconf is ~10 containers with TLS host names, SAML-only). Ruben ruled it out of local demos entirely; that hub belongs to a production federation.
**How to apply:** every app in a local demo stack logs in through Keycloak (realm generated from the launchpad seed's users). Don't list OpenConext as a gap or TODO in those READMEs; one line saying the local stack uses Keycloak is enough. Pattern: frankendesk PR #3 (Keycloak `start-dev --import-realm`, `user_oidc` registered at first container start, `KC_HOSTNAME` + `KC_HOSTNAME_BACKCHANNEL_DYNAMIC=true`). OpenProject Community OIDC was reported as enterprise-token gated; verify per version. Related: [[zuiddrecht-demo-repo]].
