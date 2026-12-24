---
name: thematiq-sets-inherit-and-stay-token-first
description: "Ruben 16 Dec 2026 - thematiq gets real set inheritance (extends -> parent tokens/overrides/dark first, child holds deltas); conduction-new stays directly on NL Design; per-set CSS consolidated into shared token-driven rules"
metadata:
  node_type: memory
  type: feedback
  hub: hub_platform
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-16T10:33:10.134Z
  visibility: public
---

16 Dec 2026, after an audit of thematiq main. As it stood: every set has one base, its `design_system`, and conduction-new, zuiddrecht, officeeu, commonground and kvk all sat on nldesign. The `extends` field was read by no PHP. Per-set override CSS was large (conduction-new 1391 lines, kvk 2401, frankendesk 2890), and 630 property pairs were repeated across sets.

Ruben's decisions:
- **Real inheritance: yes.** A set may `extends` another. thematiq loads the parent chain first (tokens, overrides, dark), so the child holds only its deltas. Lane: thematiq-inheritance.
- **conduction-new stays directly on NL Design**, not on cunningham.
- **Cleanup now: tokens first, as little per-set CSS as possible.** Generic fixes move into shared token-driven rules, so a fix lands in every set:
  - login logo tokens;
  - navigation, search and header in workplace-layout/header-workplace;
  - a shared workplace-apps/files.css;
  - dialogs and notifications in component-scopes.

  Lane: thematiq-css-consolidation, one PR at a time, because the items touch the same set files.

**Upstream every Conduction fix** (Ruben, 16 Dec 12:25): "make sure that all fixes made on the conduction style are upstreamed so that they also hit all our designs". A fix found on conduction-new goes into the shared layer, never into css/token-overrides/conduction-new.css, unless it is truly brand. The lane moves the existing non-brand rules out and adds a token-set gate that refuses new app or component selectors in override files, unless they are allowlisted with a reason. Every thematiq PR is measured on every set in use, not only Conduction.

**How to apply:** a styling fix goes in the shared component layer (component-scopes, workplace sheets) driven by tokens. A set's override file is only for what is truly that brand. Every thematiq PR proves no set gets worse: token gate, core-apps check on the main sets in light and dark at 1440 and 390, and before/after screenshots. Related: [[house-styles-are-checked-on-a-default-page-set]], [[the-drawn-boards-are-the-ui-canon]].
