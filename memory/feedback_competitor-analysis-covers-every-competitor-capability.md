---
name: competitor-analysis-covers-every-competitor-capability
description: "Ruben, Oct 2026: a competitor round must enumerate every capability the competitor itself ships (not our row list, not one theme like AI) so we can cover it; do an inverse inventory and map each item to a row or NO ROW"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Ruben, Woo round 1 (2026-10-05): "lets not hyperfocus on ai, the goal is to have a good understanding of each feature and capability of gpp so that we can cover it". Later: "How do we make sure that we have spotted every functionality and capability from gpp woo".

A matrix written from our own product's shape only measures what we thought to ask. The inverse pass on GPP-Woo found 35% of its shipped capabilities (29 of 82) had no row; on five closed products 60% (123 of 204). Rows grew 166 to 378.

**Why:** the goal is coverage (build what they have), not a scoreboard; a `no` cell says what they lack, never what they do that we lack.
**How to apply:**
- Enumerate from several independent sources: manuals, admin/model classes and settings, every screen, every API operation (also undocumented legacy routes), background jobs, Helm/config switches, release notes, the competitor's own e2e tests, and every issue (open, closed, "not planned").
- Each item maps to a row, is dismissed with a reason, or becomes NO ROW with a proposed row. A script-extracted code inventory gives a completeness number (GPP: 1,381 items, 93.3% accounted) that can be re-run per release.
- Declined ("not planned") requests are openings for us; separate superseded from genuinely declined by checking code.
- Rows derived from one competitor favour it by construction; keep the pre-promotion row set as the fair head-to-head.

Related: a private note a private note [[capability-matrix-cells-carry-release-status]]

- Earlier instance, dossiq round 3 (about 10 Sep 2026). Ruben: "the reason for matching to these competitors is to find extra capabilities that we need". He was surprised that only 206 rows and no Odoo-like open source case, issue or ticket systems had been found. He added ZAC as a column, and moved GLPI and Zammad to pipelinq's own help-desk comparison (140 rows). Round 4 then found 111 new rows.
- Origin of the read-the-code rule, 26 Sep 2026 (fleet parity wave 5). Ruben: "When we pull external software we should not just click around in it but actually go through the code, all classes, functions and UI components to look for capabilities". Also: "for each competitor also research if they have feature pages, forms (where clients can ask them for features) or repositories (where new issues for features might live)". This landed in hydra#706:
  - parity-competitor-add gained "Read the code, then drive" and "Demand signals, recorded per system".
  - Each system gets a `sources` object, with `nullReasons` for absent sources.
  - Rows carry `origin` (featureRequest, roadmap, changelog or tender) plus `originUrl`.
  - A source read without booting the product is graded source-read (hydra#708).
  - Closed-source competitors: public docs and demos only, no trial accounts.
