---
name: a-docs-run-that-passed-may-be-a-pull-request-build
description: "gh run list -w documentation.yml -L 1" without -b/-e returns the newest run of ANY event; a pull_request run builds but never deploys, so "completed success" there says nothing about the live site. Read the push run's Deploy Documentation job instead.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---
10 Dec 2026, React 19 doc-site rollout: my watch reported "docs: completed success" for openregister and integriq, but those were the PR runs (build only). Their merges carried `[skip ci]`, so no push run existed and nothing was published. A run-level success also hides a deploy job that is still queued (dossiq: run "success"-looking in the list while `Deploy Documentation` was queued).

**How to apply:** for "is it live", select the run with `-b <base> -e push` created after the merge, then read the deploy job: `gh api repos/ConductionNL/<r>/actions/runs/<id>/jobs --jq '.jobs[]|select(.name|test("Deploy"))|.status+"/"+.conclusion'`. The authority beyond that is the live page (`<meta name="generator">`), not `gh-pages` (the fleet docs deploy to a Cloudflare Worker; gh-pages is only the fallback). Script: ~/react19/verify.sh. Related: [[the-instrument-answers-about-something-adjacent]], [[docusaurus-preset-accepts-react-19-from-3-54]].
