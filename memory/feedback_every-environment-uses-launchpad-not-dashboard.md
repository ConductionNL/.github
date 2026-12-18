---
name: every-environment-uses-launchpad-not-dashboard
description: "Ruben 18 Dec 2026: every environment (cloud, every workspace-demo setup) starts on Launchpad with the Nextcloud dashboard app disabled; demos carry Mail and Pipelinq and document their accounts and use cases in workspace-demo use-cases/<setup>.md"
metadata:
  type: feedback
  hub: working-style
  visibility: public
---

Ruben, 18 Dec 2026: "all envornoments should use launchpad and not have dashbaor active", "the offce env should also have mail", "the iffice eu demo should also contain pipelinq", "our demo repository should contain a use cases folder where we hold the brands as markdowns with thier use cases (users passwords etc)".

**Rule:**
- `defaultapp` = launchpad and `occ app:disable dashboard` everywhere: cloud.conduction.nl (done 18 Dec through the provisioning API), every workspace-demo seed, smoke checks enforce it. thematiq `menu.pinned` names launchpad, never dashboard.
- Demos carry Mail and Pipelinq (Office EU included).
- ConductionNL/workspace-demo is PUBLIC: `use-cases/<setup>.md` lists accounts with LOCAL DEMO passwords only (the ones seeds set and compdiff already publishes); never a hosted environment's admin or user credential.

**How to apply:** a new demo or environment is not done until Launchpad is the start page, Dashboard is off and its use-cases file exists. Lane demos-launchpad-mail-usecases-1218 makes it permanent.

Related: [[each-brand-has-its-own-graphic-concept-and-signature-sign-in]], [[launchpad-demo-seed-of-the-boards]].
