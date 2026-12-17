---
name: one-nullable-flag-carrying-three-meanings-spins-forever
description: "A nullable boolean that means 'still loading', 'nothing to ask' and 'every ask failed' renders as a spinner with no exit. pipelinq's blast traffic block sat on Loading forever whenever the blast list was empty, and its e2e test only passed on another test's leftovers."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **A NULLABLE FLAG ASSIGNED ONLY INSIDE A LOOP IS `null` WHEN THE LOOP DOES NOT RUN**,
and if the template reads `null` as "loading" the user gets a spinner that never stops.

pipelinq's `PerformanceDashboard.fetchTrafficRows` walked `this.blasts` and set
`connected` from each answer. Three different outcomes all ended `null`:

1. still loading (correct)
2. **the blast list was empty, so nothing was asked** ← the bug
3. every request threw, and the loop's `catch` swallowed it

🔑 **COUNT WHAT WAS ASKED AND WHAT ANSWERED.** `asked === 0` must be tested BEFORE
`answered === 0`, or an empty list is reported as "every request failed" — a claim about
requests that were never sent. That ordering is the whole defect and it is one line.

## The test only passed on someone else's leftovers

The e2e case asserted "Not connected to a portal" without minting a blast to be
unconnected about. It passed whenever a sibling in the same file had left one behind, and
failed when it did not. Same family as [[a-test-that-inherits-state-instead-of-establishing-it]].

🔑 **THE TRACE SETTLES IT, THE SCREENSHOT DOES NOT.** Playwright's `trace.zip` inside the
`playwright-traces` artifact holds a `0-trace.network` file of `resource-snapshot` JSON
lines with every request's url and status. Reading it showed `GET /api/blasts?limit=50`
→ 200 with an empty list and **zero** `/performance` calls, which named the cause in one
step. `error-context.md` in the same artifact carries the accessibility snapshot, where
the block plainly read "Loading site traffic".

```
python3 -c "
import zipfile,io,json
z=zipfile.ZipFile('playwright-report.zip')
inner=[n for n in z.namelist() if n.endswith('trace.zip')][0]
tz=zipfile.ZipFile(io.BytesIO(z.read(inner)))
for l in tz.read('0-trace.network').decode().splitlines():
    s=json.loads(l)['snapshot']
    print(s['response']['status'], s['request']['url'])"
```

⚠️ `unzip` is NOT installed on this workstation. Use python's `zipfile`.

## Where the classifier has to live to be testable

pipelinq's vitest config is `environment: 'node'` and mounts no components, so a decision
kept inside a `.vue` file cannot be unit-tested at all. Extracting it to
`src/services/campaignTraffic.js` is what made six cases possible, including the
regression guard that an empty list is never called unreadable. Verified the tests can
fail by swapping the two checks back: 2 of 6 went red, both the empty-list ones.
