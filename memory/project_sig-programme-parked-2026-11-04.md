---
name: sig-programme-parked-2026-11-04
description: SIG 4-star programme wound down and parked 4 Nov 2026; resume file, overview page still to publish, docs deploy fails because deploy-docs.yml does not pass the CF secrets
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
Parked 4 Nov 2026 on Ruben's order (tokens nearly out). Resume from `~/memcap-work/sig/RESUME-2026-11-04.md`.

Still open: ORX14's unpushed security commit, held PRs awaiting review.

docs.conduction.nl deploys failed until .github#902 (proven by a green deploy, 4 Nov) because `deploy-docs.yml` called `documentation.yml` without passing `CF_API_TOKEN`/`CF_ACCOUNT_ID`. The org secrets exist; "secrets missing" was a wrong reading of the log.

**Why:** the run says the secret is empty, which reads as "not set"; a reusable workflow gets none unless the caller passes them.
**How to apply:** when a called workflow reports an empty secret, check `gh secret list --org` and the caller's `secrets:` block before asking anyone to add one.
