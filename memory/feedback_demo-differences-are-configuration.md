---
name: demo-differences-are-configuration
description: "Ruben 1 Dec 2026: when KvK, Zuiddrecht and La Frankendesk boards want different things from shared code, add a generic option with the old behaviour as default and set it per demo; never block other lanes for it"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 1 Dec 2026 10:55Z: "we should solve the issues between zuiddrecht, kvk and la frankendesk design by making things more configurable. But lets do it in a way that does not block other lanes, we need to keep some speed."

**Why:** KvK pixel work in launchpad leaked into Zuiddrecht (guard red after zuiddrecht #16 built launchpad from source: three Lp boards +2/+3 high). My first reaction was a merge freeze on unscoped launchpad visual changes; Ruben wants configurability and speed instead.
**How to apply:** every visual change in shared code (thematiq, launchpad, nextcloud-vue) ships behind a generic option named by what it does, DEFAULT = previous behaviour; each demo's seed or token set turns it on. A change found leaking is made an option in the next PR, never reverted, never a freeze. Written into the kvk-demo BUILD-BRIEF (state branch `kvk-demo/state`). Related: [[cloud-lanes-focus-on-themes-launchpad-and-demos]], [[it-is-called-la-frankendesk]], [[pages-are-manifest-config-over-abstract-widgets]].
