---
name: a-deploy-guard-grepping-a-dev-url-matched-tutorial-text
description: "A conduction.nl deploy guard that failed on any localhost:8080 in the bundle would have blocked every deploy, because 19 bundle files carry that string in academy tutorials; match the config key and prove the guard both ways"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 741fa9c3-48b2-467d-ab04-59de3374f440.md
  visibility: public
---

2026-09-19. conduction.nl had shipped for months with `pipelinqLeadEndpoint:"http://localhost:8080/..."` baked into production, so the forms reached nobody. I added a deploy step to fail a production build that still carries the dev default. First version: grep the build for `localhost:8080`.

Run against a real build, that string appears in about 19 bundle files, nearly all legitimate academy text ("Host http://localhost:8080, basic auth admin:admin"). The guard could never pass and would have blocked every deploy while reading as diligence: the mirror image of a test that cannot fail.

Fix: match the config KEY, `pipelinqEnquiryEndpoint:"http://localhost`, which hits only `main.*.js`. Proven both directions on real build output: fails with the dev default, passes with a real endpoint while four tutorial mentions sit in the same directory. Also aligned its branch condition with the deploy step (production deploys from `development`).

**How to apply:** a new guard is checked against the real artefact in BOTH directions before merge: a planted positive must fail it, and today's legitimate output must pass it.

Related: [[a-guard-must-be-checked-in-the-positive-direction]] [[a-guard-with-a-full-test-suite-and-no-call-site]]
