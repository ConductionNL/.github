---
name: an-spa-shell-answers-200-for-any-path
description: "A single-page-app host answers 200 with its shell for every path, so /sitemap.xml returning 200 proves nothing; control with a nonsense path and compare bytes, and take machine-file names from robots.txt"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

2026-10-07, Woo market survey: on every eData portal (e.g. `landvancuijk.edataloket.eu`) `/sitemap.xml` answered 200 and is not a sitemap: `/`, `/sitemap.xml` and `/does-not-exist` all returned the identical 2,967-byte Nuxt SPA body. The real DiWoo sitemap was `sitemapindex-diwoo.xml`, named only in `robots.txt`.

**How to apply:** before rating "serves X" from a 200, request a nonsense path on the same host and compare status, content type and byte count; a match means catch-all. Read `robots.txt` for the actual sitemap filenames (DiWoo has two permitted naming variants) and check `Content-Type: application/xml` plus the namespace in the body.

Related: [[a-spa-catch-all-registers-before-resources-however-last-it-looks]]
