---
name: a-lockfile-regeneration-shipped-a-component-rework
description: "An unrelated stylelint PR regenerated the lockfile and silently moved @nextcloud/vue two minors, shipping a reworked NcSelect to 11 of 20 apps — only one E2E suite noticed, and the failure said 'not stable', not 'not found'"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-stale-world
  visibility: public
---

2026-08-30. launchpad's E2E went 127 passed / 0 failed -> 127 passed / 11 failed
in 36 minutes, with no test change (both specs untouched since 2026-08-13):

    10:45  4d3819d5   @nextcloud/vue 9.9.0     E2E success
    11:21  b0a322a6   @nextcloud/vue 9.11.0    E2E failure

`b0a322a6` is *"chore(deps): adopt stylelint 17"*. `package.json` asked for
`^9.5.0`, so regenerating the lockfile for a **stylelint** change silently took
two minor versions of a UI library. 9.10.0 reworked the component:

    fix(NcSelect): floating label design using NcTextField   #8570

🔑 **The blast radius was not one app.** Eleven of twenty were already on 9.10+
and none of the others noticed, because launchpad's suite is the only one that
clicks a dropdown option. A component changed under 11 apps and exactly one
test in the fleet was positioned to see it.

## The signature that names the cause

Not "element not found" — the opposite:

    - waiting for locator('.vs__dropdown-option').nth(2)
    locator resolved to <li role="option" class="vs__dropdown-option">...
    attempting click action     -> Timeout 10000ms exceeded
      waiting for element to be visible, enabled and stable

⚠️ **`resolved to` + `attempting click` + timeout means UNSTABLE, not absent.**
Playwright requires a steady bounding box across frames; an element that never
stops moving fails here while being perfectly present. Reading this as a missing
selector sends you looking for the wrong bug entirely. A floating label that
re-lays-out is exactly what produces it.

## Bisect by run, not by reading diffs

Two E2E runs 36 minutes apart, one green one red, narrowed it to three commits;
the lockfile version at each commit named the culprit. `git log -- package.json`
would NOT have found it — package.json never changed.

Related: [[npm-peer-resolution-traps]] and the caret-vs-lockfile entry in
[[hub_build-deps-e2e]] — same family: the declared range is not what ships.
