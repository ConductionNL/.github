---
name: portaliq-local-checks-and-inherited-reds
description: "portaliq local verification traps (Oct 2026): check:specs is an && chain, check:site-edit-mode needs a production build, composer refuses a global plugin with vendor outside the clone, and 46 'Class OC not found' PHPUnit errors are inherited"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

- `check:specs` is an `&&` chain and stops at the first red; run each member alone to see everything.
- `check:site-edit-mode` (site budget test) always fails on a dev build; it needs a production build, which WSL lanes avoid.
- composer's script runner refuses a global plugin when vendor sits outside the clone; run the six `check:strict` commands directly.
- Inherited on development (verified by test name 2026-10-05): 46 PHPUnit errors, all `Class "OC" not found` (RenameDutchColumns 13, CmsCacheInvalidationListener 7, ContentController 7, PageHistory 5, MediaWriteGuardListener 5, NoticeWriteGuardListener 4, LandingPageSubmissionDispatchListener 4, CmsEditorController 1); 7 phpmd findings (SessionController, PortalShell); hydra gate-14 and gate-23 already red.

**How to apply:** compare failing test names against a clean `origin/development` run, never counts alone; re-measure, these numbers date from Oct 2026.
