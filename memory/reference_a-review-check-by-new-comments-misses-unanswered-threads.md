---
name: a-review-check-by-new-comments-misses-unanswered-threads
description: "Checking a PR for \"new review comments since X\" misses old unanswered threads and, unpaginated, even new ones; ask GraphQL reviewThreads for unresolved threads whose last comment is not ours."
metadata:
  node_type: memory
  type: reference
  hub: hub_patterns-research-and-reasoning
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-11-19T13:44:13.910Z
  visibility: public
---

On 19 Nov 2026 my "any updates?" checks on nextcloud/tables reported "no reviewer activity" three times, while
~150 of Andy Scherzinger's inline threads from 10-11 Nov on #3133-#3217 had never been answered, and blizzz had
pinged on a #3131 thread that morning. The transcript shows how: up to 6 Nov every check read GraphQL
`reviewThreads`. Andy's reviews landed 10 Nov ~12:40 and 11 Nov, after an account switch, and no check ran until
13 Nov; the 12 Nov context summary did not list them as pending. From 16 Nov every check asked "comments since
<last check>", and the first window began 13 Nov, after the reviews, so they were never inside any window. Causes:

- `GET /repos/{r}/pulls/comments?since=...` without `--paginate` returns only the first 100 comments of the repo,
  so a new reply can sit on page 2.
- "New since X" is the wrong question for a review: an old thread with no reply is still waiting on us.

**How to apply:** for every PR in a stack, ask the authority, GraphQL
`pullRequest{reviewThreads{nodes{isResolved comments(last:1){nodes{author{login} createdAt}}}}}`, and count
threads with `isResolved==false` whose last comment is not by our account. Report that count per PR, not
"no new comments". Always `--paginate` REST comment listings. Related: [[the-instrument-answers-about-something-adjacent]].

**Also count CI.** On 22 Nov "nothing open" (0 threads awaiting us) hid red CI on 7 of 20 PRs from the
push a day earlier, including a real bug (#3202) and never-run Playwright specs. A PR check reports per PR:
threads awaiting us, every reviewer's latest state (a standing CHANGES_REQUESTED blocks even when all is
answered), newer comments than ours, mergeable, and failing check runs (`commits(last:1){statusCheckRollup}`).
Specs a lane edited but was not allowed to run are unverified until a run proves them.
