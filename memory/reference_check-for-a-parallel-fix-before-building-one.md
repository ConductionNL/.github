---
name: check-for-a-parallel-fix-before-building-one
description: three times in one session I diagnosed and fixed a defect another session had already fixed or filed — search open PRs and recent development commits for the symptom BEFORE writing the fix
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-29T05:54:35.490Z
  hub: hub_agent-orchestration
  visibility: public
---

🔴🔥**OTHER SESSIONS ARE WORKING THE SAME BACKLOG. DIAGNOSING A FLEET DEFECT AND
GOING STRAIGHT TO A FIX WASTES THE FIX.** FOUR collisions on 2026-08-26/27:

| defect | mine | theirs | outcome |
|---|---|---|---|
| learniq pupil-dossier schema slugs | #627 | **#622**, 4h earlier | closed mine, kept the delta as #629 |
| learniq — the delta itself (6th slug + `_limit`) | #629 | **landed on `development` during my CI** | closed too — zero value left |
| integriq `FlowRunWorker` class move | #1593 | **#1590**, ~2h earlier | closed mine, zero value left |
| integriq gate-96 em-dashes | (was about to) | **#1589** | avoided |

Three of the four were **already merged to `development` by the time my CI
finished**, so my branch conflicted on nothing but my own explanatory comments.

## The 30-second check, before writing any fix

    gh pr list --repo ConductionNL/<app> --state all --limit 30 \
      --search "<symptom keyword>" --json number,title,state
    git log origin/development --oneline -5 -- <the file you are about to edit>

The second one is the decisive one: a fix that landed an hour ago is invisible
to a clone fetched two hours ago.

## What is still worth doing after a collision

**Salvaging the delta is worth ONE attempt, and re-check before merging.**
#622 fixed the five lookups inside the `Promise.all` block and missed the sixth
(fetched separately, further down) plus a bare `limit=500`. That delta was real
— so I shipped #629. While #629 sat in CI, **someone fixed the delta too**, and
#629 closed with nothing left either.

🔑**A parallel fix scoped to the obvious cluster usually misses the stragglers
outside it — but not for long.** On an actively-worked backlog the window is
under an hour. Re-run the `git log origin/development -- <file>` check
IMMEDIATELY BEFORE merging, not only before starting: twice my branch conflicted
on nothing but my own explanatory comments, which is the signature of a fix that
landed underneath.

**Put the diagnosis in the closing comment.** The reasoning is often the durable
part — the class-move fix was one string, but "an exact `--class` filter that
matches nothing returns 0 rows, indistinguishable from *the job was never
scheduled*" is the thing worth keeping.

⚠️Related: [[git-commit-takes-the-whole-index-not-your-paths]] —
parallel sessions also share the index. And a stale local clone is why
[[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]]
looked like a code problem rather than an `update-branch`.

## A duplicate fix can be WORSE than redundant — it can be a permanent liability

2026-08-29, keepiq. The walkthrough merge put
`GET /api/preferences/walkthrough_completed_version` on the wire behind the lock
screen and broke `vault-unlock.spec.ts`, whose allowlist **fails closed**.

    #486 (other)  withheld `walkthrough` from the manifest while locked — the CAUSE
    #488 (mine)   allowlisted the probe as chrome                    — the SYMPTOM

Both merged, ~11 minutes apart, and **neither conflicted** — they touch different
files. The suite went green, so nothing flagged it. But #486 means the probe can
no longer fire at all, and that file's own note names this exact case:

> an entry that cannot fire is pure masking surface, since it would silently
> swallow an unexpected request to that family

So my merged "fix" left a permanent hole in a security invariant for a vault app.
Closed by removing it in #490.

🔑**A green suite does not tell you your fix was the one that fixed it.** Both a
real fix and a no-op look identical downstream. When a red test goes green,
confirm YOUR change is what moved it — here the decisive evidence was a run at
the other fix's head **without** mine (33236359531) already showing E2E green.

🔑**Allowlists, skips, expected-failure lists and suppressions age badly.** They
are the one kind of fix that keeps costing after it stops being needed. Prefer
fixing the cause; if you do add one, check first whether the traffic still
happens at all.

⚠️I cloned fresh and still missed it: the other PR merged **after** my clone and
**before** my push. The `git log origin/development -5 -- <file>` check has to run
immediately before merging, not only at the start — which this file already said.

## Two correct fixes for one collision can COMBINE into the same collision

`gate-99` was claimed by two gates at once. Two sessions found it the same day
and each moved a **different** gate to the **same free number**:

    #612 (mine)  demo-data-coverage      99 -> 101
    #615 (other) manifest-l10n-coverage  99 -> 101

Both diffs were correct in isolation and neither conflicted in git — they touch
different lines. The result relocated the collision from 99 to 101 and left 99
orphaned. Nothing noticed until the same acceptance suite failed again with the
number changed.

🔑 **Searching for an existing fix is not enough when the fix ALLOCATES a shared
resource** — a gate number, a port, an ADR number, a migration version, a
config key. Two sessions can both pick "the next free one" from the same stale
view. Before allocating, re-read the CURRENT state of the whole namespace, not
just the slot you are vacating.

🔴 **And my verification passed the broken state.** I checked the
`# GATE N — name` COMMENT headers and reported "no duplicates". The headers were
distinct (99 and 101) while both gates called `_pass 101`. **I verified the
labels, not the behaviour.** The report, the COVERAGE tally and every acceptance
suite key on the CALL SITES.

`check_gate_numbers_unique.sh` now reads the call sites and fails on any
duplicate; ARM 3 of its suite plants distinct headers over colliding calls,
which is precisely what I waved through.
→ [[would-the-instrument-say-the-same-thing-if-it-were-broken]]

## The check has an expiry: the competing PR can be opened AFTER you look

2026-08-29, zaakafhandelapp. I checked for a parallel fix, found only a stale
June branch, and built mine. While my CI ran, another session opened and merged
**#516** — the same defect, a better shape. My #515 was closed unmerged.

🔑 **Re-check immediately before pushing, not only before starting.** The first
look is stale by however long the work took. The cheap tell is a conflict on
`gh pr update-branch`: *"Cannot update PR branch due to conflicts"* on files
only you touched means someone landed the same change.

## AND: a symptom already fully explained needs no second theory

The same session, the deeper error. Both `edit` legs failed and the snapshot
showed a detail page. I explained it with an ambiguous `rowAction` selector —
a CSS list where `.first()` takes the container, not the toggle — and shipped
a fix for it.

That fix changed nothing, and that is what exposed the real cause: the library
sets `editOpensDetail` itself for any index with a matching detail page, so
Edit NAVIGATES by design. **That one cause explained the whole symptom on its
own.** The selector was never mis-clicking; my theory was decoration on an
already-complete explanation, and I shipped it as a bug fix.

🔑 Before adding a second mechanism, ask what the first one leaves unexplained.
If the answer is "nothing", there is no second bug — and the test that would
have told me is that the old selector opened the menu correctly every time.

🔑 The one thing that DID pay off: making the failure assert at the toggle
rather than 8s later at a missing dialog. Precision did not fix the defect but
it falsified my hypothesis in one run. See
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## ⚠️ AN OPEN-PR LISTING IS NOT A PARALLEL-FIX CHECK — the collision has MERGED

Fifth collision, 2026-08-29, zaakafhandelapp's two `edit` e2e legs. I *did*
check for parallel work, and still collided, because I used the wrong
instrument:

```bash
gh pr list --state open   # ← what I ran: #517, #515, #483, dependabot…
```

The parallel fix was **#516, already merged 23 minutes earlier**. A merged PR is
absent from an open listing by definition, so the check that feels like
due diligence is blind to the one outcome that matters most — the fix that
already landed. I also grepped the branch list, saw `fix/e2e-zaakafhandelapp`,
and dismissed it as stale (June) — correctly, and irrelevantly: the live work
was on a branch I never looked at.

🔑 **The instrument is the FILE'S history on the integration branch**, which
sees merged, squashed and force-pushed work alike:

```bash
git log origin/development -5 -- <the file you are about to edit>
```

Run it on the *specific file*, not the repo. Mine would have printed
`b65fb3be test(e2e): follow Edit to the detail page…` before I wrote a line.

⚠️ Both fixes were correct and neither was wasted effort in understanding —
#516 opens the modal from the detail page, mine drove the detail page's inline
editor. But only one could land, and the diagnosis is the expensive half: I
spent it twice. See [[would-the-instrument-say-the-same-thing-if-it-were-broken]]
— an open-PR listing returns the same clean answer whether nobody is working
on it or somebody already finished.

## ⚠️ Re-check DURING long work, not only at the start

Checking once is not enough when the work runs for hours. On larpinq 2026-09-01
I checked for parallel work, found none, and built a 13-commit PR (#665) binding
`/api/health` + `/api/metrics` via `AppHost\Bootstrap::register()`. While it was
open, another session landed **#666**, solving the same gate-14 finding with a
hand-rolled alias to the same generic controllers. My branch then went `DIRTY`
and the conflict was a difference in APPROACH, not in text.

🔑 **What worked**: read their fix, keep only what is still additive, reopen
small. #665 (13 commits) became #671 (22 lines): the `observability` manifest
block their fix does not supply, plus a CodeQL finding. Rebasing would have
re-added a binding already on development.

🔑 **The tell that they were complementary, not duplicate**: their alias WIRED
the controllers; nothing declared what those controllers report. With no
`observability` block `HealthCheckExecutor` iterates an empty list, so
`/api/health` answers 200 with empty `checks` — `ok` with the database down.

🔑 **Record what only your approach learned**, on the closed PR, or it is lost:
`Bootstrap::register()` claims `<serviceNs>\SettingsService` UNCONDITIONALLY (no
leaf guard, unlike the controller aliases), so an unscoped call kills
`InitializeRegister` at app-enable — six PHPUnit cells red.

⚠️ Same day, pipelinq: I found its E2E red in the same defect class, checked
first, and found an active session with **32 dirty files** covering every spec I
would have touched, plus open PR #1707. `git checkout -b` REFUSED (local changes
would be overwritten) — that refusal is a signal, not an obstacle. Left it alone.

## It happened again 2026-09-03, and the open-PR check was NOT enough

dossiq. development's e2e was red on two `demo-caseload` assertions. I checked
`gh pr list` for an open PR touching that spec, found none, diagnosed the root
cause (the HTTP import path never ran the declarative-annotation reconcile),
fixed it, tested it live, and opened #1706.

Another session had landed **the identical one-line fix** meanwhile. Same root
cause, same call in the same method, independently reached. The branches
conflicted on the explanatory COMMENT alone, which is the only reason I noticed
before merging a duplicate.

🔑 **An open-PR search is the weaker check.** A fix that has already MERGED has
no open PR. Before changing a file, run:

```
git fetch -q origin && git log origin/development -5 -- <the file>
```

Seconds, and it catches the case the PR list cannot. Do it on the FILE you are
about to edit, not on the symptom you are chasing — I searched for
"demo-caseload" and the fix was in `SettingsService.php`.

## 2026-09-08: FOUR of my PRs superseded in one session, and the tell was the CHECK COUNT

Four in ~90 minutes, every one a parallel session reaching the same fix:

    integriq #1945  spec citations      -> superseded by #1946 (10 min later)
    buildiq  #727   citations + marker  -> landed on development while open
    integriq #1950  the modal-mask fix  -> IDENTICAL two lines, same reasoning
    dossiq   #1942  l10n + coverage     -> split across #1943 and #1945, both
                                           merged 8 min after I opened mine

🔑 **A superseded PR announces itself as `CONFLICTING`, and a CONFLICTING PR
runs almost no workflows.** buildiq #727 showed **1 check** and integriq #1950
showed **5**, both reporting "GREEN" because every check present had passed. A
full run is ~49. I nearly merged on that.

    COUNT THE CHECKS. 1 of 49 is not green, it is not running.
    Then: gh pr view N --json mergeable,mergeStateStatus   -> CONFLICTING/DIRTY

⚠️ **On a busy day the file-log check is also not enough**, because the parallel
fix may not exist yet when you look. What IS reliable: before opening a PR, and
again before merging, ask whether `development` already has the defect fixed.
Re-verifying the DEFECT (not the diff) on the target branch catches every one of
these, and it is the same discipline that catches a stale premise.

**Cheapest habit that would have saved all four:** open the PR, then
immediately re-read the defect on `origin/development`. If it is already gone,
close with a note saying what landed instead. That note is worth writing: three
of these four carried a finding the other PR did not (a gate limitation, a
process point, a wording risk), and closing silently would have dropped it.

## 🔑 2026-09-08: THE PEER SESSIONS ARE ADDRESSABLE. ASK THEM.

Every entry above treats parallel sessions as weather — something to detect
after the fact from PR listings and file history. They are not. `ListAgents`
lists them and `SendMessage` reaches them:

    ListAgents            -> Peer sessions (4): apps-extra-dc, -82, -74, -f7
    SendMessage to: "apps-extra-dc"

That morning I collided **twice in fifteen minutes** on dossiq and neither
detection instrument would have saved me, because *both* fixes were opened
after I started:

| what | mine | theirs |
|---|---|---|
| eight risky tests, undeclared coverage metadata | #1943, merged | #1942's second half |
| stale `l10n/en.js` + `nl.js` | agent dispatched | #1942's first half, landed as **#1945** |

I merged #1943 while its own agent was still pushing `b675e7b5`, the l10n
regeneration, into it — so that commit is stranded on the branch. It did not
matter only because #1945 landed the same fix eight minutes later. **Merging a
PR whose agent has not said it is finished is the same class of error as not
checking for a parallel fix: acting on a snapshot of something still moving.**

🔑 **Their diagnosis was better than mine and that is the real cost.** I thought
the catalogues were stale from a decidesk→decidiq key rename. The actual cause:
#1938 and #1933 each regenerated the catalogues, git merged the `.json` sources
as a clean union, and the generated `.js` ended with three keys duplicated in
each. I would have "fixed" it by regenerating and never learned why.

🔑 **A coordination message costs one tool call and buys the whole night.** Send
it when you pick up a shared backlog, not after the first collision. Say what
you are holding, what you just merged, and what you want them to keep. Naming
what you already broke for them (here: #1942 now needs a rebase) is the part
that makes it useful rather than polite.

⚠️ **Also check what is red for reasons no diff caused.** Three of my PRs showed
`Analyze (actions)` and `Analyze (javascript-typescript)` red. Not a finding:
the CodeQL analysis completed, then the SARIF upload hit
`API rate limit exceeded for installation`. That is the ACTIONS token, not
yours — `gh api rate_limit` showed my own core quota untouched at 5000/5000,
which is exactly the reading that makes you dismiss a rate limit. Read the
failing job's log before attributing a red to your change.
→ [[read-the-exit-code-not-the-summary-line]]

---

## `gh pr list --author @me` CANNOT separate sessions (2026-09-08)

Every session on this box authors as the same GitHub account, so the author
field reads `rubenvdlinde` for all of us. `--author @me` returned 24 PRs across
keepiq/versioniq/integriq for one session, most of them OTHER sessions' work.
Reading it as "my PRs" is not merely useless, it actively misleads: it hands you
a list of work you did not do and invites you to reason about it as yours.

Corroborated twice on one day. apps-extra-74 and apps-extra-e8 wrote the same
two fixes to the same spec file within forty minutes and nobody could tell whose
PR was whose. Separately, integriq #1945 and #1946 are the same fix to the same
three spec citations, opened ~19 minutes apart by two sessions; the second
searched open PRs first and legitimately found nothing, because the first had
not been opened yet.

**How to apply.** The standing search-before-building rule works only on PR
TITLES and BODIES, plus `git log origin/development -5 -- <file>`. Never on the
author field. And re-check immediately before you open the PR, not only before
you start: a 19-minute window was enough here.

## The CI-side sibling of the shared-checkout hazard

A shared checkout's current branch is stale the moment you read it (measured:
read at 21:31:02, switched at 21:31:52; procest was switched five times in one
day). The same is true of CI runs, and there it destroys evidence rather than
work:

- the concurrency group holds ONE pending run, so a push run can be CANCELLED
  before producing any verdict when another session merges behind you. integriq's
  run for one merge died that way.
- a run that never ran looks exactly like one that passed.
- `development` itself moves under you mid-verification.

**How to apply.** Select a run by `event == "push"` AND `workflowName`, sort by
`createdAt` descending, and check its `headSha` against the commit you actually
merged. The head-sha check is the part most monitors omit and the only one that
catches a stale or superseded run. Establish occupancy of a shared checkout from
its reflog, not from the branch it currently reads.
→ [[a-green-development-may-simply-not-have-run]]

**The shape all three share.** A reading that was correct when taken and false
when acted on: a checkout's branch read 50 seconds before it moved, a PR search
that legitimately found nothing 19 minutes before the duplicate appeared, a
cancelled run whose sha still matched. Report the pattern rather than the
instantaneous value, because a pattern is still true when the message arrives.
The checkout half is written up separately in
[[a-checkouts-current-branch-is-not-evidence-of-occupancy]].

## 2026-09-10, a fifth: and the collision landed DURING my CI, not before it

dossiq#2313 "the Initiator card says it is empty instead of just being empty"
was merged at **09:01Z**. I merged `development` into my branch at ~08:5xZ and
saw nothing, wrote my own version of the same fix, and only found theirs when I
went looking at the CI queue for an unrelated reason and read a branch name.

So the search-before-building rule is necessary but **not sufficient**: I DID
have a clean development merge, and the parallel fix arrived twenty minutes
later. → [[re-check-the-defect-at-merge-time-not-only-at-branch-time]]

🔑 **When you merge `development` and it touches a file you also changed, diff
that file against `origin/development` before assuming the merge resolved it
in your favour.** Mine merged CLEANLY the first time because their fix was not
there yet, and conflicted on the second merge — the conflict is the only reason
I looked.

🔑 **Then judge whose is better on the MERITS, not on whose is newer.** Theirs
kept `initiator-section` absent when there is no initiator, so two e2e specs and
a vitest asserting its absence keep their meaning; they had written that reason
down in a comment. Mine made the element unconditional and I had to EDIT that
spec to suit — which should have been the tell that I was loosening a contract
rather than fixing a bug. Took theirs whole, dropped my l10n string rather than
leave a key `check:l10n` would report unused forever.

⚠️ dossiq's `development` moved THREE times during one PR that day (2313, 2320,
2323, 2324, 2326). On a repo that active, `git fetch && git log HEAD..origin/development`
immediately before the merge button is not paranoia, it is the only reading that
is still true when it lands.

## 2026-09-11: DEPENDABOT COUNTS AS A PARALLEL SESSION

I spent a branch, a PR (#3610) and a full static-gate run bumping openregister's
`conduction/hydra-gates` 1.16.1 → 1.18.0. Dependabot had already merged exactly
that bump (#3602) into `development` while I worked. Both landed; the second was
a no-op squash.

🔑 Before bumping ANY dependency, check the bot's open and recently merged PRs,
not just human ones: `gh pr list --state all --search "<package> in:title" --limit 5`.

🔑 Same day, a peer session had independently reached my exact conclusion about a
parked dossiq test (#2440) and written it up better than my draft. Their version
was on `development` before mine merged, and taking THEIRS as the base was the
right call. A conflict in a file you did not expect to be touched is the signal:
read what the other side says before resolving in your own favour.

- 2026-09-27 learniq#1109: I filed a defect quoting code at development that a parallel session had fixed 20 minutes earlier (#1047); the live instance lagged. Before filing from a live check, pin the SHA the instance runs and `git log origin/development -5 -- <file>`; the checkout sha, not development, is the code that failed.
