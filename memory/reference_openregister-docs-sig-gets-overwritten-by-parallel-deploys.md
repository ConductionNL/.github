---
name: openregister-docs-sig-gets-overwritten-by-parallel-deploys
description: "openregister.conduction.nl/docs/sig/ (maintainability, security) went 404 three times on 2026-11-11/12 because a parallel session deployed the openregister-docs worker from a ref without docs/sig; deploy-docs.py now refuses that and a session watcher redeploys main"
metadata:
  type: reference
  node_type: memory
  hub: ops-incidents
  visibility: public
---

**What happened:** openregister's docs/sig pages live on main (c3cb81dae), on the Cloudflare worker `openregister-docs`. They went 404 at 11:09Z and 11:29Z on 2026-11-11, and again on the morning of 2026-11-12. Each time, another deploy replaced the whole worker with a build from a ref that lacked docs/sig. A Workers static-assets deploy replaces everything; it does not merge. Ruben suspected the parallel dossiq competitor-analysis session (screens and specs).

**Guard, 2026-11-12:** `~/memcap-work/ci-local/deploy-docs.py` has REQUIRED_PAGES and ALLOWED_REFS. openregister deploys only from `main`, and only if the build has docs/sig/{index,maintainability,security}/index.html. A raw `wrangler deploy` bypasses that guard. So a session cron curls the 3 URLs every 30 minutes, redeploys main on a non-200, and records the culprit from `wrangler deployments list --name openregister-docs`.

**How to apply:** never deploy openregister-docs except through `deploy-docs.py openregister --ref=main`. When starting a parallel session that touches openregister docs, tell it this rule. For a new page that must survive, add it to REQUIRED_PAGES.

Related: [[conduction-docs-cloudflare-workers-hosting]] [[hosted-ci-down-until-december-2026]]
