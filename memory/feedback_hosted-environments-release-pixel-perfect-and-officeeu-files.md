---
name: hosted-environments-release-pixel-perfect-and-officeeu-files
description: "Ruben 12 Dec 2026: no hosted environment (cloud.conduction.nl, mijn.*, *.commonground.nu demos, Zuiddrecht) is released before it is picture perfect against its drawn boards; office.eu MUST have Files views designed AND implemented"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-12T16:12:40.600Z
  visibility: public
---

Ruben, 12 Dec 2026, while planning the environments programme (cloud.conduction.nl with the new Conduction dashboard, mijn.conduction.nl and mijn.commonground.nu client portals on cloud.conduction.nl, static commonground.nu site with portaliq stats, dawo/vng/proxy/officeeu demo workspaces on commonground.nu, the Zuiddrecht municipal demo): "before we release any of this we of course need to make it picture perfect", and "for euro office it's very important that we also have Files views designed and implemented".

**Why:** these environments are customer-facing demos and partner showcases; a look that drifts from the boards undercuts the pitch, and office.eu's product IS a file-centred office suite (EU Drive is its live product).

**How to apply:** every environment's release gate is a pixel diff of the live tenant against its /screens boards (see [[ui-rounds-merge-on-local-green-and-pixel-diff]]), not just "it deploys". For office.eu, plan and build Files boards (list, grid, sharing, details/preview) in design-system set `screens-src/officeeu/` and the matching thematiq `officeeu` token set + Files styling before officeeu.commonground.nu ships. Related: a private note, [[office-eu-brand-facts]].
