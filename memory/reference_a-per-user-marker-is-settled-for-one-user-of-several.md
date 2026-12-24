---
name: a-per-user-marker-is-settled-for-one-user-of-several
description: globalSetup settles the support dialog, walkthrough and wizard for the logged-in admin only, so any spec that logs in as a second user meets an unsettled mask
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

`global-setup.ts` records the support note, the walkthrough and the setup wizard
through **the logged-in admin's own preference**. Every one of those markers is
PER USER, so the suite settles them for exactly one of the people it logs in as.

Any spec that authenticates as a second account — a seeded `recipient`, a
grantee, a throwaway account provisioned mid-run — meets an unsettled mask.

**Measured on launchpad 2026-09-06:** after the wizard and the select z-index
were both fixed, "recipient sees the shared dashboard in their switcher" was the
last failure standing, with `data-testid-modal="cn-support-dialog"` intercepting
a `.launchpad-sidebar-toggle` the same log called visible, enabled and stable.

**How to apply:** settle it in the SEED script, per account, with `occ`:
`occ user:setting <uid> <app> pref_support-dialog-seen 1`. occ is the only thing
there that can write ANOTHER user's preference — the app's own
`/api/preferences/support-dialog-seen` writes the caller's.

launchpad's seed.sh already had this shape for `firstrunwizard` (disabled
instance-wide, with a comment naming this same test). The support dialog needed
the same treatment one layer on.

Related: [[cnapproot-mounts-a-support-dialog-that-masks-every-click]],
[[adopting-cnapproot-brings-a-setup-wizard-that-masks-every-click]].
