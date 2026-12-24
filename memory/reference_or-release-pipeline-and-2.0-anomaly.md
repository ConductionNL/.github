---
name: or-release-pipeline-and-2.0-anomaly
description: OpenRegister release pipeline — beta=patch+1 of stable tag; 2.0.0-beta.9 is an anomaly; unpublish needs NEXTCLOUD_APPSTORE_TOKEN
metadata:
  node_type: memory
  type: reference
  originSessionId: 91b02e74-2f1f-423b-8278-9c1fa359fa06
  hub: hub_release-and-branch-protection
  visibility: public
---

OpenRegister (and fleet) release/versioning, learned 2026-07-02:

- **Version is NOT from `info.xml`.** Source `info.xml` is stale (`0.2.x-unstable.*` on all branches, even inside release tags). The shared reusable workflow `ConductionNL/.github/.github/workflows/release.yml@main` computes the version:
  - **beta** = latest STABLE tag (`^v[0-9]+\.[0-9]+\.[0-9]+$`) with **patch+1** + `-beta.<timestamp>` → from `v1.1.1` that's `1.1.2-beta.<ts>`. NOT commit-driven.
  - **unstable** = `<stable>-unstable.<ts>`.
  - **stable** = a commit-driven `next_version` action (semantic-release-like) on `main`.
- **App-store publish**: `POST https://apps.nextcloud.com/api/v1/apps/releases` with `Authorization: Token $NEXTCLOUD_APPSTORE_TOKEN`, `"nightly": true`. **Unpublish**: `DELETE https://apps.nextcloud.com/api/v1/apps/openregister/releases/nightly/<version>` with the same token. That token is a CI secret — NOT available locally; the user/CI must run store unpublish.
- **`openregister 2.0.0-beta.9` is an ANOMALY.** It == `origin/beta` HEAD (current beta code) but mislabeled 2.0.0. The `v2.0.0-beta.1..9` tags are lightweight, first appeared 2026-06-12, and do NOT match the patch+1 automation (which would make `1.1.2-beta`). Likely from a manual tag or the legacy commit-driven shared `release-beta.yml@main` reacting to `refactor!:`/`feat!:` breaking commits (SOLR + Register/Schema publishing removal; @self.files opt-in).
- **Duplicate release workflows**: OR repo had `release.yml` (unified) PLUS leftover `release-beta.yml` + `release-stable.yml` (on development+beta, not main), all firing → double publish. Removed via codeberg PR #242 (2026-07-02).
- **Fix-the-2.0 order** (see runbook): unpublish 2.0 from store FIRST (needs token), THEN delete `v2.0.0-beta.*` tags + their GH/codeberg releases, THEN re-release beta (→ `1.1.2-beta`), THEN `occ app:update openregister --allow-unstable` on the target. NC "beta" update channel can upgrade 1.1.1→1.1.2-beta but never downgrade.
- **Why it matters**: OpenCatalogi 1.1.0-beta.4 needs OR's AppHost engine, which only exists in the OR beta line → the mislabeled 2.0 is the only store build with AppHost. See [[opencatalogi-directory-outage-2026-07-02]] · [[opencatalogi-clean-install-wizard-blocker]].
