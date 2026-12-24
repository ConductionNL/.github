---
name: nextcloud-vue-development-has-a-real-ruleset-and-an-admin-bypass
description: nextcloud-vue development requires 3 status checks; an admin bypass was added 2026-09-04 so admin merge works while CI is bottlenecked.
metadata:
  node_type: memory
  type: reference
  originSessionId: c63f71ff-7620-4d21-9497-b3d33f5e4d6d
  modified: 2026-09-04T05:19:15.089Z
  hub: hub_release-and-branch-protection
  visibility: public
---

**`nextcloud-vue` is the one fleet repo whose `development` is genuinely
gated.** Every other app's `development` is advisory. Ruleset **21721744**,
"Development required checks (nextcloud-vue)", requires three contexts:

- `quality / Quality Report`
- `Playwright (e2e)`
- `Dist sideEffects (tree-shaking)`

🔑 **While those checks are QUEUED, `--admin` does NOT get you through, and
neither does the REST merge endpoint.** Both refuse with
`Repository rule violations found / 3 of 3 required status checks have not
succeeded: 1 expected`. The documented `gh api -X PUT .../merge` workaround is
for a GraphQL 404, which is a DIFFERENT failure; it does not lift a ruleset.
A check that never STARTED blocks exactly like a failing one.

**Changed 2026-09-04, on Ruben's explicit instruction, because CI was
bottlenecked:** a bypass actor was added rather than the checks removed.

```json
{"bypass_actors":[{"actor_id":5,"actor_type":"RepositoryRole","bypass_mode":"always"}]}
```

`PUT repos/ConductionNL/nextcloud-vue/rulesets/21721744` with only that key
preserves `rules` and `conditions`.

✅ **REVERTED 2026-09-05** once the Actions queue drained (0 queued in
openregister and nextcloud-vue), on Ruben's instruction. `PUT` the same ruleset
with `{"bypass_actors": []}`. Verified by READING the ruleset back, not by the
PUT response: `bypass_actors: []`, `enforcement: active`, and all three checks
still listed. **The bypass is the exception, not the posture** — reach for it
only while the queue is genuinely blocking, and put it back the same day.

See [[org-rulesets]] and
[[local-verify-then-admin-merge-when-ci-is-bottlenecked]].

- 2026-11-04 harvest (session 2c393fa6, 26 Oct 2026): auto-merge is also switched off in this repo, so `--auto` cannot queue a PR behind the required checks. Merge by hand after all three complete (seen on #1956, where `--admin` and the merge API were both refused while they ran).

- 2026-11-23 harvest (session e7f5038b, 25 Oct 2026): asked "we could also merge on successful local testing", Ruben chose (AskUserQuestion) "Bypass on beta/main only": development keeps ruleset 21721744 with no bypass, while the beta and main promotion PRs already merge at once through the org-admin bypass. The time sink was the integrator also running the full Playwright suite locally (1.8 h on 24t1q, with load timeouts); since then the nc-vue integrator runs only the 14 local gates and GitHub's Playwright on development decides.
