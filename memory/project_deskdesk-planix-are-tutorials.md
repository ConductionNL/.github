---
name: deskdesk-planix-are-tutorials
description: "DeskDesk and Planix are academy tutorials, not standalone register apps — don't list them in apps-catalog.js or /connext/ workspace apps"
metadata:
  node_type: memory
  type: project
  originSessionId: dfd05a58-2c07-419d-8fc2-d8d4731e8f7c
  hub: hub_programmes
  visibility: public
---

DeskDesk and Planix are **academy tutorials**, not standalone Conduction apps. They live at `conduction-website/src/pages/academy/deskdesk-tutorial-*` (and the Planix walk-through), plus they have their own docs sites (deskdesk.conduction.nl, planix.conduction.nl) and GitHub repos under ConductionNL.

**They MUST NOT appear in:**
- `conduction-website/src/data/apps-catalog.js` PRESENTATION map (the actual /apps register)
- `/connext/` `<PlatformDiagram>` `Workspace Apps` (`bottom-left family: 'workspace'`) panel
- Any "in-house apps" listing on conduction.nl

**They MAY appear in:**
- `/academy/*` tutorial pages
- Their own docs sites (`{slug}.conduction.nl`) — those are the tutorial's docs

**Why:** Listing tutorials in the apps register misleads visitors into thinking they're products to install. The tutorials exist to teach app-building (OpenBuilt-style), not to be installed and used as standalone apps.

**How to apply:** When auditing /apps or /connext/ or proposing new entries: skip DeskDesk and Planix unless the task is academy/tutorial-related. If they later become real shippable products, the user will explicitly say so — until then, treat them as tutorial-only.

Sequence: added to register in PRs #41/#42 (2026-05-14), removed in PR #43 the same day after the user corrected the framing.

SUPERSEDED IN PART (2026-10-08, session e37d5442): Planix is no longer tutorial-only. It shipped as the real fleet app **Planninq** (app id `planninq`, docs planninq.conduction.nl, planix.conduction.nl redirects there, product page www.conduction.nl/apps/planninq). Ruben asked for it to be on the Connext page, and Planninq plus Humaniq were added to the /connext/ Workspace Apps panel (EN and NL) in ConductionNL/conduction-website#241. The "do not list" rule now applies to DeskDesk only. See [[connext-app-diagram-is-hand-written-per-locale]].
