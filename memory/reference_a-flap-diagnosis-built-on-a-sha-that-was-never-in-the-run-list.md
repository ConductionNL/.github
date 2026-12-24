---
name: a-flap-diagnosis-built-on-a-sha-that-was-never-in-the-run-list
description: "I called a consistent regression flaky because my own fleet sweep reported a green run at a SHA that does not exist in that repo's history, and I never checked it against gh run list"
metadata:
  node_type: memory
  type: reference
  originSessionId: 80d88ba7-0991-4ca5-968d-f77a146e7621
  modified: 2026-09-01T23:02:24.872Z
  hub: hub_ci-run-state
  visibility: public
---

**2026-09-02, opencatalogi.** WOO-517 (`content-search` surfaces a body-text-only match) failed. I diagnosed a flake and merged a PR widening its poll from 10s to 30s. The fix did nothing: the test still returned an empty array after 30 seconds.

The diagnosis rested on a table I built from my own fleet sweep:

| SHA | result |
|---|---|
| `c402608d` | red |
| `a07067af` | **green** |
| `6012ff52` | red |

Red-green-red is the classic flap signature, so I stopped there. **`a07067af` does not appear anywhere in opencatalogi's run history.** The actual history is green at `f1566753` and red on every run after `c402608d` — a clean regression at the beta-to-development sync carrying the WOO-536 search rework.

🔑 **A SHA that a summary produced is not evidence until it appears in `gh run list`.** The sweep loop was building `sha` and `res` from separate `jq` passes over a per-app list; whatever misaligned them, the output looked exactly like real data. One `gh run list --branch development --limit 20` would have shown four SHAs, none of them the one I was reasoning about.

```bash
# the check that costs one call and settles it
gh run list --repo "$R" --branch development --workflow code-quality.yml --limit 20 \
  --json databaseId,headSha,status,conclusion,createdAt \
  --jq 'sort_by(.createdAt)|reverse|.[]|"\(.createdAt[0:16]) \(.headSha[0:8]) \(.conclusion)"'
```

⚠️ **Red-green-red is only a flap if all three runs exist.** Two reds with an imagined green between them is a regression, and the difference decides whether you widen a timeout or bisect. The same sweep also reported filinq red when its latest run was green (it caught the failing twin of two runs on one SHA) — see [[the-same-sha-run-twice-settles-flaky-versus-broken]], which is the correct instrument and the one I skipped.

**Second failure in the same session, same root:** I asserted a client-index search field with a page-wide `input[placeholder*="search" i]` plus `.first()`. That matched Nextcloud's own hidden unified-search input in the header, earlier in the DOM, so a correct page failed on an element that was never the subject. Same family as [[a-new-tab-strip-steals-every-getbyrole-tab-lookup]]: **`.first()` on a page-wide selector finds the PLATFORM's element, not the app's.** Scope to the container and assert by role.

Related: [[hub_ci-lies]], [[would-the-instrument-say-the-same-thing-if-it-were-broken]], [[i-measured-the-wrong-version-three-times]]

## 2026-09-03: it cost me a FALSE RED on a fleet sweep

The variant that bit: I did not take `[0]`, I took **the first row whose
conclusion is success-or-failure** out of `--limit 12`, believing that skipped
only in-progress/cancelled rows.

```bash
# WRONG — "first conclusive in list order"
gh run list --limit 12 --json conclusion \
  -q '[.[]|select(.conclusion=="success" or .conclusion=="failure")][0].conclusion'
```

For decidiq that returned a **failure from 08-03**, a month stale, while its ten
most recent runs that day were all `success`. I reported the app red, went and
diagnosed the month-old Newman failure, and only noticed when the run's date did
not match the commits.

🔑 **Sort by `createdAt` yourself before picking anything:**

```bash
gh run list --limit 15 --json createdAt,status,conclusion | python3 -c "
import json,sys
d=json.load(sys.stdin); d.sort(key=lambda x:x['createdAt'], reverse=True)
c=[x for x in d if x['conclusion'] in ('success','failure')]
print(c[0]['conclusion'] if c else 'NONE')"
```

🔑 **Print the run's DATE next to its verdict in any sweep.** The single thing
that would have caught this instantly is `RED decidiq (newest conclusive 08-03)`
— a date a month older than the branch's commits is self-evidently wrong, while
a bare `RED decidiq` is not.

🔑 Report **`unreadable` as its own bucket**, never folded into green: a
rate-limited or empty response must not read as a pass. Same session, an
all-zero tally turned out to be `gh`'s SECONDARY rate limit while
`gh api rate_limit` still showed 5000/5000 quota.

## `gh run list` windows are UNSTABLE, not just unordered — 2 false reds in one hour

Worse than "not newest-first": **the same query with a different `--limit`
returns a DIFFERENT SET of runs.** Measured 2026-09-03 on pipelinq:

```
gh run list --limit 10  -> newest is 09-02T18:23 success   (correct)
gh run list --limit 15  -> newest conclusive is 07-30      (a month stale)
```

Sorting by `createdAt` yourself is necessary but NOT sufficient — I sorted, and
still got the month-old row, because it was not in the same window. Two false
reds in one hour from this (decidiq, then pipelinq), each sending me off to
diagnose a failure that had been fixed weeks earlier.

🔑 **Use the REST endpoint for any sweep you will act on:**

```bash
gh api "repos/<org>/<repo>/actions/workflows/code-quality.yml/runs?branch=development&event=push&per_page=10"
```

It is time-ordered and stable. `gh run list` is fine for a glance, never for a
verdict.

🔑 **Always print the run's DATE beside its verdict.** `RED pipelinq (07-30)` is
self-evidently wrong next to today's commits; a bare `RED pipelinq` is not. Both
false reds were caught by the date column and nothing else.

🔑 **Keep `unreadable` as a third bucket**, distinct from green and red — a
rate-limited or empty response must never count as a pass.
