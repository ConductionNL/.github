---
name: a-stable-element-that-cannot-be-clicked-is-covered-not-slow
description: "Playwright's 'element is visible, enabled and stable' followed by a timeout means the click was INTERCEPTED, not that the element never settled — and the trace names the intercepting element, which a pinned dependency can hide entirely"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-probe-design
  visibility: public
---

2026-08-30. launchpad had 11 E2E failures reading:

    TimeoutError: locator.click: Timeout 10000ms exceeded.
      - waiting for locator('.vs__dropdown-option').nth(3)

That reads as "the dropdown option never appeared or never settled", and I
spent a long time on that reading. **It is the wrong one.** The Playwright
trace's call log says:

    - locator resolved to <li class="vs__dropdown-option">
    - attempting click action
      - element is visible, enabled and stable          <- SETTLED
      - <div class="visibility-rule-row__actions"> ... intercepts pointer events

🔑 **`element is visible, enabled and stable` followed by a timeout is an
INTERCEPTION, never a slow render.** Playwright retries the click because
something else is on top. The trace names the covering element; the failure
message never does.

**Get the trace, not the log.** The run's `playwright-traces` artifact carries
`error-context.md` per failure with the full call log:

    gh api repos/O/R/actions/runs/<id>/artifacts
    gh api repos/O/R/actions/artifacts/<id>/zip > traces.zip

⚠️ Tally the interceptors rather than reading the first one. The first trace
named `visibility-rule-row__actions`, so I fixed the stacking there — and the
failure set did not move, because a frequency count over the whole log said:

    70x  modal-mask            <- Nextcloud's modal backdrop, the real one
    24x  checkbox-content__text
    20x  dashboard-config__hint
    18x  visibility-rule-row__actions

A z-index inside a modal cannot lift a dropdown above the modal's own mask if
the dropdown has been **teleported out of the modal to body**. That is the
actual defect, and it is invisible if you fix the first name you see.

## The pin that hid it

`@nextcloud/vue` 9.10 gave NcSelect a floating label (#8570), making the
control taller so its menu finally reached the elements below it. Pinning to
9.9.0 made all 11 pass, which looked like a library regression and was not:
**the stacking bug was ours all along, latent, and the taller control merely
exposed it.** A dependency pin that "fixes" many tests at once is evidence
about geometry, not about the dependency.

⚠️ A local reproduction that PASSES does not clear the version. Mine passed on
9.11 with CI's exact seed, because interception depends on layout that differed.
Two CI runs on 9.11 produced an identical 11-test failure set; that is
determinism, and it outranks one green local run.

Related: [[an-unseeded-e2e-run-blames-the-api]] and
[[a-verification-environment-richer-than-production]] — the other two ways an
e2e environment answers a question you did not ask.
