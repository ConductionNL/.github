---
name: a-defect-below-every-app-produces-local-workarounds-and-no-global-fix
description: "openregister's frontend bundle was never built on CI, and four fleet apps independently wrote local workarounds instead of one global fix; the countermeasure already existed, scoped one app too narrowly"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  visibility: public
---

🔴🔥**A DEFECT ONE LAYER BELOW EVERY APP PRODUCES N PLAUSIBLE LOCAL DIAGNOSES
AND NO GLOBAL ONE.** openregister's `/js/` is gitignored and the shared
workflow's `npm run build` is scoped to `inputs.app-name`, so **39 repos** mount
openregister with no frontend. `IntegrationGlobalScriptListener` installs
`window.OCA.OpenRegister.integrations` from that bundle, so every `type:
"integration"` widget renders empty.

🔑 **Silent by construction: a missing bundle returns Nextcloud's HTML error
page with status 200, not a 404.** Nothing errors; the widget just shows nothing.

## Four teams wrote four workarounds and none could reach the cause

| app | workaround | cost |
|---|---|---|
| integriq | `test.skip()` on its integration-leaves spec | that spec has **never once run** |
| hermiq | hardcoded 503 exception for that exact filename | 29 hits in one run |
| dossiq #2052 | narrowed the assertion past the integration sections | see below |
| dossiq | (the fix) a build step in the shared workflow | |

Every one was locally correct. None could reach `ConductionNL/.github`, which is
where the missing step was.

🔑 **The tell is not that a workaround is wrong. It is the SAME workaround
appearing in repositories whose teams never spoke.** That coincidence is only
visible from above, and it was found by grep, not by anyone reporting anything.

⚠️ **The fourth arrived 32 minutes BEFORE the global fix was measured**, carrying
a comment asserting a permanent property of CI (*"which CI never has"*) that was
about to become false. Careful work, reasoning from an environment fact someone
else was mid-way through deleting.

## 🔑 The countermeasure already existed, aimed one app to the left

dossiq's `ci-seed.sh` **already** fetches its own bundle over HTTP and fails
unless the response is real JavaScript of non-trivial size, with a comment
explaining the 200-not-404 mechanism exactly. A different author understood this
failure mode completely and scoped the check to the app under test. Both that
check and the build step asked *"is my app's frontend present"* and never *"is
every frontend on this instance present"*.

**So the fix is not a new process. It is a check we already wrote, aimed
slightly wrong.** Prefer widening an existing guard to proposing a habit.

⚠️ Do NOT reach for "search before writing a workaround" here. It is already a
standing lesson, it did not fire, and for it to fire the author would have had
to search another repo's open PRs from inside dossiq while holding a red spec.

## Merging the fix makes honest red appear

Exposure is **two** repos, not 39: only reads of the in-page registry move.
integriq and decidiq have specs that go skip → runs. A spec that skips in 100%
of runs reads as coverage → [[a-red-e2e-job-that-never-started-playwright]].
