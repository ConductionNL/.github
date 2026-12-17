---
name: docusaurus-preset-fleet-v3
description: Current canonical version of @conduction/docusaurus-preset across the fleet (supersedes the 2026-05-13 ^2.6.1 snapshot)
metadata:
  node_type: memory
  type: project
  originSessionId: 5bb04f14-b8e0-4a4a-9e35-6fdf874f71cf
  hub: hub_programmes
  visibility: public
---

As of 2026-05-20, the canonical version of `@conduction/docusaurus-preset` across the Conduction docs fleet is **`^3.12.0`** (or newer; see semantic-release tags at `@conduction/docusaurus-preset-v*` on `ConductionNL/design-system`).

**Why:** semantic-release auto-publishes from `main` on every `feat:` / `fix:` commit. v3.0.0 dropped the 3D hex-prism (`<cn-hex-prism>` + HexPrism wrapper) and trimmed family colour tokens from 5 stops to 2 (`-300`/`-500` only, dropping `-50`/`-100`/`-700` for mint/gold/coral/lavender/terracotta/forest/gray/workspace/workspaceblue). v2.0.0 renamed PartnerCard tier slugs (`partner/certified/strategic` → `host/service/certified`).

**How to apply:** When auditing a consumer site, read the **remote `development`** branch via `gh api repos/ConductionNL/<repo>/contents/docs/package.json?ref=development | jq -r .content | base64 -d | grep docusaurus-preset` — local checkouts in `apps-extra/` are often stale (`^1.x` / `^2.x` shows as the local version while the remote dev is on `^3.x`). Don't waste a round opening "bump from v1" PRs against repos whose remote is already on v3.

**Current snapshot (2026-05-20):** Every consumer in [[journeydoc-rollout]] is on `^3.x` in `origin/development` (most on `^3.6.0`); `nextcloud-vue` was the last v2 holdout and was merged to `^3.12.0` on `beta` via PR #260. The historical `^2.6.1` claim in [[journeydoc-rollout]] is a frozen-in-time 2026-05-13 snapshot — accurate for that date, no longer current.

**Two repos still need a human:** `procest` and `softwarecatalog` `docs/package-lock.json` is owned by `www-data` (working tree unwritable for `rubenlinde`); `sudo chown -R rubenlinde:rubenlinde` before any docs-side dep work. See [[branch-consolidation-2026-05]] which already flagged this for procest.

**Distinct from `@conduction/nextcloud-vue`:** that separate library is on its own version axis (`^1.0.0-beta.x`) and lives on the `beta` branch of `ConductionNL/nextcloud-vue`. The `^1.0.0-beta.31` canonical claim in [[openbuilt-chain-decisions]] is about *that* package and is unrelated to the docusaurus-preset version covered here.
