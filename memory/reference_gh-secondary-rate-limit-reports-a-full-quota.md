---
name: gh-secondary-rate-limit-reports-a-full-quota
description: "Polling many repos trips GitHub's SECONDARY rate limit; every gh call returns empty, a status tally reads all-zero, and gh api rate_limit still says core 5000/5000"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-09-02T19:32:05.931Z
  hub: hub_ci-run-state
  visibility: public
---

Measured 2026-09-02 while sweeping 18 apps: a status loop calling
`gh run list` + `gh run view` across 19 repos, every ~60s from a Monitor **plus**
per-turn checks, started returning **empty output for every call**. The tally
printed `pass=0 running=0 failing=0` — which reads as "nothing is running" and
is in fact "nothing was measured".

⚠️ **`gh api rate_limit` said `core: 5000/5000`.** The core quota was untouched.
The block is GitHub's **secondary** (abuse-detection) limit, which that endpoint
does not report. The real error only appears when you drop `2>/dev/null`:

```
HTTP 403: API rate limit exceeded for user ID …
```

**🔑 Two habits that would have caught it:**

1. **Never `2>/dev/null` the call you are drawing a conclusion from.** The
   suppression turned a loud 403 into a silent empty string, and the JSON parse
   then failed into "0". Same family as
   [[would-the-instrument-say-the-same-thing-if-it-were-broken]].
2. **A tally that drops to zero across the board is an instrument failure, not a
   result.** 14 passing to 0 passing in one poll is not something CI does.

**Cost control when watching a fleet:** poll the FEW repos still outstanding,
not all of them; one call per repo per pass, not `run list` + `run view`; and
put a `sleep` between repos. A Monitor polling 19 repos a minute alongside
per-turn manual checks is what tripped it. Back off ~10 minutes and the
secondary limit clears on its own.

Related: [[measuring-a-live-fleets-verdict]] for the other ways a fleet-wide
verdict lies.


## ⚠️ The near-identical second failure: `2>&1` corrupts the JSON

Chasing the 403 above, I switched the same calls to `2>&1` so the error would be
visible. Every call then reported "API ERROR" — and that was NOT the rate limit.
Snap's `gh` prints

```
WARNING: cannot start document portal: dial unix /run/user/1000/bus: …
```

to **stderr on every invocation**, so `2>&1` prepends it to the JSON and
`json.loads` dies on line 1. Two different faults, indistinguishable at a glance,
and I misread the second as the first still being in force.

**🔑 Filter the warning, do not suppress the stream:**

```bash
gh ... --json x 2>&1 | grep -v "cmd_run.go\|WARNING" | python3 -c '...'
```

That keeps a real `rate limit exceeded` visible while letting valid JSON parse.
Check for the error string explicitly before parsing, rather than treating every
parse failure as one cause.

**Content-creation variant (2026-11-10 22:57Z).** With ~58 cloud lanes plus local lanes opening PRs on one account, `gh pr create` failed with `GraphQL: was submitted too quickly (createPullRequest)` and REST `POST /pulls` with `403 ... temporarily blocked from content creation`, while `rate_limit` showed core 3707/5000 and graphql 4950/5000. The block is per ACCOUNT, so every lane is hit at once, and a lane that retries in a loop is stopped by the block-polling hook. 🔑 Lane briefs need a "PR create refused: push the branch, list it under HAND-OFF with the body file, do not retry" rule; the coordinator opens the PRs in one spaced batch later.
