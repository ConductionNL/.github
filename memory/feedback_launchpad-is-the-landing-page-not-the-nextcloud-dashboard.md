---
name: launchpad-is-the-landing-page-not-the-nextcloud-dashboard
description: "Ruben, 2026-10-06: the employee's landing page is launchpad (the 'Mijn werkdag' template), not Nextcloud's own core dashboard with app widgets added to it"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

Asked to "get dossiq and pipelinq active again on http://localhost:8080/apps/dashboard/", I added dossiq and pipelinq widgets to Nextcloud's core dashboard. Ruben: "you have used the normal conduction dashboard for the landings page but should have used launchpad".

What the fix on :8080 was (2026-10-06): launchpad mount on development, personal dashboards switched on, the shipped "Mijn werkdag" template installed as default for everyone (`occ launchpad:template:install mijn-werkdag --default`), Nextcloud's default app set to launchpad, and the start page shown without the left navigation panel (launchpad setting "Start page without navigation panel", launchpad#798).

**Why:** the Zuiddrecht workplace design puts one cross-app start page in front of the employee ("Vandaag eerst", my work per app); the core dashboard is not where that lives.

**How to apply:** when Ruben talks about a landing page, start page or dashboard for an employee, build or configure it in launchpad (templates, export/import, cross-app attention feed). Use the Nextcloud core dashboard only when he names it explicitly.

Related: [[zuiddrecht-pixel-programme]] [[launchpad-mydash-halfrename]]
