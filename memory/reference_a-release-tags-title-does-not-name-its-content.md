---
name: a-release-tags-title-does-not-name-its-content
description: A dossiq -unstable release carried PR #1729's title but not its code; only grepping a marker symbol inside the installed tree caught it
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

2026-09-03, rig proof: `dossiq v0.3.12-unstable.20260903102722` carried the **title of PR #1729** and did **not contain it** — no `lib/Repair/ProvisionAssignedGroups.php`, and the template actions were still on the step. The next tag (`…103449`) was the real one. The release job had been cut from a commit that merely *mentioned* the PR.

🔑 Version ordering would never have caught this, and neither would the release title. **Grep a marker symbol from the merged diff inside the INSTALLED tree**, per app, every time. This is the sharper edge of [[a-newer-version-number-is-not-evidence-the-fix-is-in-it]]: there the version was newer but stale; here the *title itself* lied.

Companion rig lessons from the same run:
- **`:8614` is not exclusively yours.** Another session was running its own e2e suite against the shared proof rig throughout. Stand up a private compose project on a free port (`dossiq-proof4` on :8624) and re-prove every finding there before reporting it.
- **`nextcloud:34-apache` ships `firstrunwizard` enabled**, and its modal intercepts pointer events, producing a wall of e2e failures that look like selector rot. CI's git-checkout install does not have it. `occ app:disable firstrunwizard` before any browser leg.
- **`occ upgrade` is a no-op on a fresh install** ("No upgrade required"), so *everything* install-time is `repair-steps/install` — a step registered only under `<post-migration>` silently never runs. See [[a-pass-ending-not-suspended-is-not-terminal]] for the sibling "registered but never armed" shape.
