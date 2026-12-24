---
name: e2e-against-a-build-that-ships-the-traffic-client-posts-real-page-views
description: "conduction-website's deploy workflow builds with PORTALIQ_TRAFFIC_ORIGIN set and then runs Playwright against that build, so every page a test loaded posted a real page_view to the production portaliq collector: 46 of the first 58 stored events came from localhost:4173."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: 27101462-b364-425a-a41f-9e1dcf8f185e.md
  visibility: public
---

2026-09-22, the day traffic measurement was switched on for www.conduction.nl. Reading the stored
events showed `pageLocation: "http://localhost:4173/"` on 46 of 58: the suite's own preview server.
Local runs did most of it, but `deploy.yml` builds WITH the traffic variables and then runs the e2e
suite (chromium, mobile and webkit) against that build, so every deploy would add a batch. The
collector accepts it because a slug-only post is resolved without any host check.

Fix (conduction-website, merged): `e2e/base.js`, a Playwright test base that aborts the collector beacon
POST; all 12 specs import it instead of `@playwright/test`. The settings FETCH is left alone so the
client still runs its real code path and a throwing client still fails the suite. Proven with a
control: without the block one spec run moved the live count 62 -> 64, with it 0.

Traps met while proving it:
- `git checkout <spec>` to make a control reverted the import change in those files, and the next full run posted 67 events. Restore controls with the edit, not with checkout.
- Clean residue afterwards through the OpenRegister object API (48 deleted), and recount.

**How to apply:** any build that embeds a live analytics, error or beacon endpoint must have that
endpoint blocked in its test harness, in a shared base every spec imports, so a new spec cannot forget
it. Check a fresh analytics store for test hostnames before trusting its first numbers.

Related: [[conduction-nl-traffic-measurement-is-wired-through-two-switches]] [[the-instrument-answers-about-something-adjacent]]
