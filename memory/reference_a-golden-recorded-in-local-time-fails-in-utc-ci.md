---
name: a-golden-recorded-in-local-time-fails-in-utc-ci
description: A golden/snapshot test that records local dates on this Europe/Amsterdam box goes red in UTC CI (one hour off); pin TZ=UTC in the spec and run it under both zones before pushing
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---
On 3 Nov 2026 openregister development went red on `src/services/branchyHelpers.golden.spec.js › reads date strings` (from #5406): the golden was recorded locally in Europe/Amsterdam (+01:00), CI runs in UTC, so every received date was an hour off. Local runs were green, so the lane, its gates and the merge pass all saw green until CI on development. The red then blocked every openregister PR, because the merge pass skips an app whose development is red.

**Rule:** a golden records dates timezone-free: local dates/times by their local fields, instants by their ISO UTC time. Setting `process.env.TZ` inside a jsdom jest spec has no effect (only TZ set before jest starts does). Run it once with `TZ=UTC` and once with the local zone in the environment before pushing. Same family as [[a-green-suite-exits-1-without-a-coverage-driver]]: the local environment differs from CI in a way the test silently depends on.
