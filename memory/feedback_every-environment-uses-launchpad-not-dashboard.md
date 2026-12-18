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
- `defaultapp` = launchpad everywhere and thematiq `menu.pinned` names launchpad, never dashboard.
- 🔴 **Do NOT disable the dashboard app yet.** Launchpad reads its widget cards from the dashboard APP's OCS API (`/ocs/v2.php/apps/dashboard/api/v2/widget-items`); disabling it on cloud on 18 Dec made that 404 and emptied the cards, so it was re-enabled the same morning. Disabling becomes safe only after lane launchpad-widgets-without-dashboard-1218 moves Launchpad onto core's `OCP\Dashboard\IManager`. Until then smoke checks assert defaultapp and pins, not a disabled app.
- Demos carry Mail and Pipelinq (Office EU included).
- ConductionNL/workspace-demo is PUBLIC: `use-cases/<setup>.md` lists accounts with LOCAL DEMO passwords only (the ones seeds set and compdiff already publishes); never a hosted environment's admin or user credential.

**How to apply:** a new demo or environment is not done until Launchpad is the start page, Dashboard is off and its use-cases file exists. Lane demos-launchpad-mail-usecases-1218 makes it permanent.

Related: [[each-brand-has-its-own-graphic-concept-and-signature-sign-in]], [[launchpad-demo-seed-of-the-boards]].
