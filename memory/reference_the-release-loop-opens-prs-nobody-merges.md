---
name: the-release-loop-opens-prs-nobody-merges
description: "The shared release.yml opens a version-bump PR it never merges (230 accumulated), and on stable-versioned repos it computes a DOWNGRADE — .github#562"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-26T09:28:42.364Z
  hub: hub_release-and-branch-protection
  visibility: public
---

🔴🔥**AN AUTOMATION THAT OPENS A PR BUT NEVER MERGES IT ACCUMULATES ONE PER RUN —
230 OPEN PRs ACROSS 17 REPOS** (25 openregister, 26 shillinq, 17 integriq/buildiq).
`ConductionNL/.github` `release.yml` bumps the version, tags it, then opens a PR
because it cannot push at a protected branch (GH013 would take the release down).
The step ends at `gh pr create`. Nothing closes the loop.

**Neither obvious fix works as-is:** `--admin` needs admin (github.token is not),
and `--auto` needs `allow_auto_merge`, which is **false on every fleet repo**.
Fix = enable auto-merge fleet-wide + `gh pr merge --squash --auto`. Filed as
.github#562; the settings change was NOT applied.

🔴🔥**AND MERGING THE BACKLOG BLINDLY WOULD HAVE DOWNGRADED TWO APPS.** Where
`development` carries a STABLE version, the unstable line computes from a base
predating it: integriq `0.3.4` → `0.2.25-unstable`, thematiq `1.1.0` →
`1.0.0-unstable`. The other 15 were genuine forward bumps
(`X-unstable.<old ts>` → `X-unstable.<new ts>`). 🔑**"newest PR wins" is not the
same as "newest version" — compare the version, semver-aware, before merging.**

Cleared 2026-08-24: 15 merged, 186 closed superseded, 29 closed as downgrades.

## ✅ ROOT CAUSE FOUND AND FIXED 2026-08-26 — .github#578

🔴🔥**THE BUMP COMMIT CARRIED `[skip ci]`, WHICH SUPPRESSED THE ONE *REQUIRED*
STATUS CHECK, SO AUTO-MERGE COULD NEVER FIRE.** `[skip ci]` suppresses EVERY
workflow on the PR — including `merge-hygiene.yml`, whose job **"Conflict markers
and PHP syntax"** is the **single required context on `development` in all 17
repos**. A required check that never runs is never satisfied.

The tell was unmistakable once seen: `MERGEABLE/**BLOCKED**` with **every check
green**. Only CodeQL reported at all (default-setup CodeQL ignores the marker),
so the PR looked healthy and simply never landed. 73 of 74 green open PRs
fleet-wide were release bumps in exactly this state.

🔑**A PR THAT IS GREEN *AND* BLOCKED IS MISSING A REQUIRED CHECK, NOT FAILING ONE
— compare the required contexts against the checks that actually ran.**
🔑**`[skip ci]` IS NOT SCOPED TO "THE EXPENSIVE SUITE"** — it takes the cheap
required smoke check with it. Also lands in the **squash commit message**, so it
suppresses workflows on `development` too (that is how `sync-to-beta` got skipped).

Fix = drop `[skip ci]` from the bump commit (public-repo Actions minutes are $0,
so the cost objection that justified it was already void). The #566 auto-merge
guard was working the whole time — `auto=YES` on every release PR — it just had
nothing to fire on.

Defect 2 (downgrade computation) still live.

## ⚠️ GATE 2 IS ORG-LEVEL AND REMAINS OPEN (decided 2026-08-26: sweep manually)

Removing `[skip ci]` made the workflows CREATE, but every run lands at
`conclusion: action_required` because the PR author is `app/github-actions`.

🔑**Setting the REPO policy does not clear it.** All 17 repos were set to
`first_time_contributors_new_to_github` and verified stuck; release PRs created
afterwards were still held. An **organisation-level** policy governs it, and
reading or changing that needs `admin:org`, which the working token lacks.

**Ruben's decision: leave it, sweep manually.** So every fleet sweep must include:

    for r in <repos>; do
      gh run list --repo ConductionNL/$r --limit 60 --json databaseId,conclusion \
        --jq '.[]|select(.conclusion=="action_required")|.databaseId' \
      | xargs -I{} gh api -X POST repos/ConductionNL/$r/actions/runs/{}/approve
    done

123 runs approved across two passes on 2026-08-26. It rebuilds every release cycle.


## Defect 2 affects FIVE apps, and I found three by fixing my own sweep scope

2026-08-27. Previously named: integriq, thematiq. Sweeping all **21** fleet apps
added **humaniq, versioniq, planninq**.

The test is mechanical: if `development`'s `<version>` has NO prerelease suffix,
every `-unstable.<ts>` bump sorts BELOW it —
`0.2.0-unstable.20260827023555 < 0.2.0`.

    for r in <all 21>; do
      v=$(gh api ".../appinfo/info.xml?ref=development" ... | grep -oP '(?<=<version>)[^<]+')
      case "$v" in *-*) ;; *) echo "$r carries STABLE $v";; esac
    done

🔴🔥**I had been sweeping 17 apps and reporting fleet-wide counts from them.**
`zaakafhandelapp`, `humaniq`, `versioniq` and `planninq` held **44 open PRs**
no sweep had ever looked at, so every count I reported was understated by 44.
All four pass both membership tests. This is exactly the warning in the fleet
list: an app missing from the list is invisible to every sweep — and I
reproduced it while holding the warning in context.

🔑**Derive the sweep list from the membership TEST, never from a remembered
list.** See [[fixing-one-instance-of-a-defect-class]].

## Gate 2 accumulates FAST, and it looks exactly like a slow queue

2026-08-27. Approved **83** held runs at 09:20. By 15:40 the same sweep
approved **180 more** — six hours, 21 apps. It rebuilds continuously, not once
per release cycle.

🔴🔥**A RUN HELD AT `action_required` PRESENTS AS A CHECK THAT HAS STARTED AND
IS SIMPLY TAKING A LONG TIME.** Seven PRs sat at "1 pending of ~46" for over two
hours. `startedAt` was set and `conclusion` was null, which reads as in-progress;
the fleet showed queued=64 / in_progress=15, which reads as a deep queue. I
diagnosed it as CI being busy. It was **stopped**, waiting on approval that only
a human gesture (or this sweep) supplies.

Two of the seven merged within a minute of the sweep.

🔑**Run the approval sweep FIRST in any fleet session, and again before
concluding anything about queue depth.** "Pending for hours" is a symptom of
gate 2 far more often than of load.
🔑The tell that separates them: a genuinely queued run has **no** `startedAt`;
a held run's *workflow* is approved-pending while its jobs never start. Cheapest
discriminator is just to run the approve loop and see whether the number is
non-zero.

## Full-session measurement: ~710 approvals in one day

2026-08-28, batches as I hit them: **83, 180, 198, 67, 68, 32, 80**. It refills
within hours, continuously, and is by a wide margin the largest recurring drag
on this fleet.

🔴🔥**A HELD RUN CAN HAVE ZERO JOBS AND `status: pending`.** Not just
"conclusion null with startedAt set" — the run object may carry **no jobs at
all**, so `.../runs/<id>/jobs` returns an empty array. Any check that reads a
named job from a run ("is E2E green?") sees *nothing* and cannot distinguish
held from not-yet-scheduled from absent.

Concretely: shillinq's verification run sat at `status=pending, jobs=0` and my
monitor printed `E2E: null` indefinitely. It was not queued behind capacity —
it was **stopped**, and one approve call started it.

🔑**Run the approve sweep BEFORE diagnosing any "slow" or "stuck" run.** It is
one cheap loop and the count is the answer: non-zero means the queue was never
the problem. I diagnosed "CI is busy" twice today over a gate that was simply
holding.

🔑**A monitor watching for a job that does not exist yet waits forever.** Give
any run-watching loop an explicit `jobs == 0` branch that says *held or not
scheduled*, never silently `continue` — see
[[a-loop-that-continues-on-error-reports-a-blackout-as-success]].

⚠️Still unfixable at repo level: the policy is organisation-scoped and needs
`admin:org`. Worth escalating to a human with that scope — the manual sweep
costs a batch every couple of hours, forever.

## `pending` with zero jobs is NOT the same as `action_required`

Refinement on the above, learned by getting it wrong. A run with **zero jobs**
has at least three distinct causes, and they need different responses:

    conclusion == "action_required"   -> HELD on the gate. Approve it.
    status == "queued", jobs == 0     -> jobs not materialised yet. Wait.
    status == "pending", jobs == 0    -> neither. Often SUPERSEDED by a newer
                                         run for a newer head; it may never run.

I built a monitor that printed "held on the approval gate, needs approving" for
any zero-jobs run. It fired on a `pending` run that was **not** action_required,
I approved 24 unrelated runs, and the count did not change — because that run
was simply superseded.

🔑**Test `conclusion == "action_required"` explicitly.** "Zero jobs" is a
symptom shared by three states, not a diagnosis.
🔑**When a run sits `pending` with no jobs, check whether a NEWER run exists for
a newer head** — `gh run list --workflow X --event push --branch development`
and compare `headSha` against the branch tip. The old one is usually dead.
⚠️On a fleet this busy the tip moves during the investigation: I twice tracked a
run for a head that was no longer `development`. Re-read the tip each poll, or
pin the run id deliberately and say which commit it describes.

## ⚠️ THIS CLASS CANNOT REACH ZERO — measured 2026-08-31

Merging a version-bump PR pushes to `development`, which triggers `release.yml`,
which opens **a fresh bump PR with a new timestamp**. Merged 20 of them across
the fleet and watched them regenerate within minutes:

```
launchpad #498  1.0.23-unstable.20260831051055   merged
launchpad #500  1.0.23-unstable.20260831053319   opened by the merge
stackiq  #877 -> #879,  larpinq #627 -> #629,  planninq #497 -> #499, …
```

Same version, new timestamp. So "merge every open PR into development" is not a
reachable end state while this loop runs on every push: **one open bump PR per
app is the steady state, not a backlog.** Count the OTHER classes when judging
whether the queue is drained, and do not treat a regenerated bump as work left
undone.

🔑 A merge sweep of 54 PRs also **moves every `development` HEAD**, so every
app's E2E verdict goes stale at once — 21 apps went from "13 success, 0 red" to
`none=20` in one wave. That is not a regression and must not be reported as one;
it means nothing has been measured against the new code yet. Related:
[[a-merge-sweep-can-outrun-its-own-ci]], [[i-measured-the-wrong-version-three-times]].
