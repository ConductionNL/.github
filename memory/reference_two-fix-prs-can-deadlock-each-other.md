---
name: two-fix-prs-can-deadlock-each-other
description: "Two PRs each failed exactly the check the other fixed, so neither could ever go green alone — and a broken linter/test hides the findings it would otherwise report, so fixing one config surfaces a second wave of failures"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-run-state
  visibility: public
---

2026-08-30, launchpad. Two independent defects each hid the other, then their
fixes deadlocked:

    #424 (hoist @vue/server-renderer)  ->  fails  Vue Quality (stylelint)
    #425 (stylelint config)            ->  fails  Frontend Tests (unit)

Neither could ever be green on its own. An unattended merge guard that waits
for green waits forever, and reports "pending" rather than "impossible" — so
the deadlock is invisible in exactly the place you would look for it.

🔑 **When two PRs on one repo each stay red on a check the other fixes, stop
waiting and combine them onto one branch.** Verify all the checks pass together
there before opening it, and close the pair with a note saying why they could
not be separated.

## A broken checker hides its own findings

Both defects were "the tool could not run at all", not "the tool found
problems":

    vitest     63 files failed, 0 tests ran   <- Cannot find package
                                                 '@vue/server-renderer'
    stylelint  exit 78                        <- Could not find
                                                 "stylelint-config-recommended"

⚠️ **Fixing the configuration surfaces a second wave.** Making stylelint run
revealed 44 real violations it had been silently not reporting, including a
genuine CSS bug (`background` shorthand after `background-color` /
`background-image`, which discards both). Budget for that: the config fix is
not the end of the work, it is the start of it.

## And then the two fixers fought

`stylelint --fix` de-indented six wrapped selector lines; `prettier --write`
re-indented them. Each fixer broke the other's check — an unwinnable loop.

Both stylelint rules involved (`indentation`, `string-quotes`) are DEPRECATED
in stylelint 15, *because* formatters do this better. Resolve in favour of the
formatter and leave the linter judging semantics. Two tools formatting the same
bytes is the bug.

Related: [[npm-peer-resolution-traps]] — the peer that resolves upward and so
must be hoisted, which is what broke the suite here.
