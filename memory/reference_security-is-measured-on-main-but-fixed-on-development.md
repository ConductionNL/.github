---
name: security-is-measured-on-main-but-fixed-on-development
description: "Dependabot alerts and composer advisories are scanned on the DEFAULT branch (main), but the fleet fixes dependencies on development. So a fix can be done and the alert still open, and main can be vulnerable while development is clean."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-30T16:56:39.456Z
  hub: hub_ci-stale-world
  visibility: public
---

🔴🔥 **The fleet fixes dependencies on `development`, but GitHub measures them on `main`.**
Dependabot alerts and the `Security (composer)` gate both read the **default branch**. Every
fleet app defaults to `main` except a handful. So the two questions come apart:

- *"Is the fix merged?"* → answered on `development`.
- *"Is the alert open?"* → answered on `main`.

**Measured 2026-08-30.** `phpcsstandards/phpcsutils` CVE-2026-65954 (arbitrary code
execution, affected `>=1.0.0-alpha1,<1.2.3`): **every** app sampled had `1.2.3` on
development, and **7 of 12 still had the vulnerable `1.2.2` on main** — petstore, dossiq,
filinq, stackiq, hermiq, launchpad, pipelinq. Clean on main: openregister, opencatalogi,
thematiq. The fix was already done everywhere and the exposure was still real.

🔑 **So "we fixed it" and "the alert is open" can both be true, and neither is wrong.** Before
concluding a dependency fix has not happened, read the lock on **both** refs. Before
concluding it *has*, read `main`.

## What this makes the release train

Promoting development → beta → main is not only a release activity: **it is how security
fixes actually reach the branch that is scanned.** Merging dependency PRs into development
drains nothing measurable on its own.

⚠️ **But the promotion is coupled to the certificate queue.** Promoting a *renamed* app to
main lands its new `<id>` there, and Nextcloud issues one signing certificate per id, so the
release breaks the moment the id arrives — see
[[seven-fleet-apps-cannot-publish-a-release]]. As of 2026-08-30 only `thematiq` had crossed
that line, and it went red the same day.

So the safe promotion order is: **apps whose `<id>` is unchanged first** (hermiq, launchpad,
pipelinq, petstore, openregister, opencatalogi, zaakafhandelapp, portaliq, shillinq), and
renamed apps only after their cert lands.

## Corollaries

- A **grouped `npm_and_yarn` Dependabot PR is worth far more than its title suggests.** Three
  such merges on 2026-08-30 cleared **192** alerts: opencatalogi 134→38, openregister 62→36,
  thematiq 100→30. Each read as a routine docs/lockfile bump.
- **A partial fix leaves the alert open and looks like a failure.** conduction-theme#182 took
  top-level `brace-expansion` to 5.0.9, but a copy nested under `style-dictionary` stayed at
  5.0.8, still in range, so the count did not move. 🔑 read the alert's
  `vulnerable_version_range` against **every** copy in the lock, not just the top-level one.
- **Alerts can name a manifest that no longer exists.** dossiq and integriq carry ~169 alerts
  against `docusaurus/package-lock.json`, a directory development deleted 2,368 and 1,584
  commits ago but `main` still has. Those clear on promotion, not from any dependency change.

Related: [[hydras-default-branch-main-is-721-commits-stale]] (same shape, one repo),
[[composer-audit-reads-vendor-not-the-lock]].
