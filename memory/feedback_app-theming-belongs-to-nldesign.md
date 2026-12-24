---
name: app-theming-belongs-to-nldesign
description: "App-specific theming / token sets belong in NlDesignTheme (nldesign), not OpenBuild — OB consumes it as a leaf"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 62006e25-8bbc-4e3a-89d5-a641e6a874e7
  modified: 2026-07-25T07:21:23.604Z
  hub: working-style
  visibility: public
---

App-specific design (per-app theme, colour palette, token sets) must be owned by **NlDesignTheme (the `nldesign` app/library)**, which should support app-specific design and token sets as a first-class feature. OpenBuild (and every other fleet app) then **consumes** that as a leaf — it does not implement its own theming.

**Why:** nldesign owns the `--nldesign-*` design-token layer fleet-wide (government theming, WCAG compliance). Building a parallel per-app theming/contrast stack inside OpenBuild duplicates that ownership and fragments the token system — the same integrations-are-not-leaves / consume-don't-rebuild rule that applies to OpenRegister abstractions.

**How to apply:** The real feature ("apps can carry their own palette/tokens within WCAG bounds") is built IN nldesign — app-scoped token sets + the scoped-CSS applier + contrast guardrail live there. OpenBuild's leaf is a thin selector: pick/name a token set, which nldesign applies. (2026-07-25: the `app-theming` change (openbuild PR #15/#16) built the contrast check + scoped applier inside OpenBuild and had to be reverted and rebuilt as an nldesign feature + OB leaf.) Mirrors [[public-forms-belong-to-portaliq-and-openregister]], [[integrations-not-leaves]], [[shared-deps]]. See also [[nldesign-ocp-symlink-and-analyzer-theatre]] for nldesign build/test setup.
