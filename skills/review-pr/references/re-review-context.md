**For batch mode**: run in parallel for every PR where `{PR_MAP}[PR_NUMBER].isRereview=true`.
Skip any PR where `isRereview` is false.

Skip this step entirely if no PR in `{PR_LIST}` is a re-review.

For single-PR mode: skip if `{IS_REREVIEW}` is false.

---

> **Platform note.** The `gh api` calls below are the github form. For gitlab / gitea (Codeberg/Forgejo) substitute the endpoints from [git-host.md](git-host.md) §3.5 (reviews, inline comments, PR-level comments) — the logic (filter by user + date, classify replies, build PRIOR/RESOLVED/STILL_OPEN sets) is identical on every host.

## Fetch all new activity since the last review

Run these three queries (in parallel where possible):

```bash
# 1. All commits in the PR
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/commits \
  --jq '[.[] | {sha:.sha, message:.commit.message, date:.commit.author.date}]'

# 2. PR-level comments (issue comments, not inline review comments)
gh api repos/{OWNER}/{REPO}/issues/{PR_NUMBER}/comments \
  --jq '[.[] | {id:.id, user:.user.login, body:.body, created_at:.created_at}]'

# 3. All inline review comments
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/comments \
  --jq '[.[] | {id:.id, user:.user.login, in_reply_to_id:.in_reply_to_id,
               body:.body, path:.path, line:.line, created_at:.created_at}]'
```

From the results, derive:

- **`{NEW_COMMITS}`**: commits whose `date` is after `{LAST_REVIEW.submitted_at}`.
- **`{NEW_PR_COMMENTS}`**: PR-level comments whose `created_at` is after `{LAST_REVIEW.submitted_at}` AND `user` is not a bot (skip `github-actions[bot]`, `codecov[bot]`, etc.).
- **`{PRIOR_COMMENTS}`**: inline comments where `user == {CURRENT_USER}` AND `created_at <= {LAST_REVIEW.submitted_at}`. This is `{CURRENT_USER}`'s scope for the analysis brief (what the subagent has to answer for). Co-reviewer inline comments are NOT in this set — they get handled by Step 24's author-split rule directly against the full thread list, not through this filter.
- **`{THREAD_REPLIES}`**: inline comments where `created_at > {LAST_REVIEW.submitted_at}` AND `in_reply_to_id` is one of the IDs in `{PRIOR_COMMENTS}`.

---

## Early-exit gate — no new activity

**Check AFTER all three queries above have run.**

If ALL of the following are true:
- `{NEW_COMMITS}` is empty
- `{NEW_PR_COMMENTS}` is empty (ignoring bot comments)
- `{THREAD_REPLIES}` is empty

Before asking the user, check whether the prior pass left useful cleanup on the table:

- **Unresolved threads** — fetch the unresolved thread set per [post-inline-comments.md](post-inline-comments.md) "Resolve prior threads" (github) or [codeberg-thread-resolve.md](codeberg-thread-resolve.md) Step 1 (codeberg/gitea). If non-empty AND every finding has been acknowledged-as-resolved in a prior reply or fix commit, the useful action is thread cleanup, not another analysis pass.
- **Partial-verification continuation** — a prior pass that posted "Resolved in <sha>" replies for *some* findings but ran out of context/turns before finishing the rest. No new commits land in the gap. The job is unfinished — verify the un-replied findings against the existing fix commit and finish the cleanup.

→ Use AskUserQuestion:

> **"No new activity since your {LAST_REVIEW.state} on {LAST_REVIEW.submitted_at}."**
>
> There are no new commits, no new PR comments, and no replies to your review
> comments. Continuing would re-run the same analysis on unchanged code.
>
> | Option | Description |
> |--------|-------------|
> | **Resolve threads only (Recommended when {N_UNRESOLVED} > 0 AND all findings were acknowledged in prior replies)** | Skip analysis. Run Step 24's resolve protocol on every still-unresolved thread that was acknowledged in a prior reply or fix commit. |
> | **Quick — verify outstanding findings only (Recommended when the prior pass replied to some but not all findings)** | The prior pass posted "Resolved in <sha>" replies for some findings but stopped mid-way. Verify only the un-replied findings against the existing fix commit, post the missing replies, then submit APPROVE + resolve ALL threads. |
> | **Stop** | End the skill run. Nothing has changed to review. |
> | **Continue anyway** | Proceed with a full re-review of the current diff. |

- **Resolve threads only** → jump directly to Step 24 with `{ADDRESSED}` populated from the unresolved-and-acknowledged set. Skip Steps 10–23; run Step 24, then only the verdict-or-status-comment decision of Step 25 (if all blockers were CI/process-only, post a status-update PR-level comment instead of submitting a fresh review — see Step 25's verdict-form decision).
- **Quick — verify outstanding findings only** → treat as a partial-verification continuation: `{STRICTNESS_MODE} = Quick`, `{ANALYSIS_SCOPE} = un-replied findings only`. Run Step 8's "Verify author claims" pass on each un-replied finding against the existing fix commit; do NOT dispatch a fresh analysis subagent. Post the missing "Resolved in <sha>" replies via `POST /pulls/{n}/comments/{id}/replies`, submit APPROVE in Step 25 if all clean, then run Step 24's resolve mutation on **every** still-`isResolved:false` thread (not just newly-replied ones — earlier threads that were replied but never resolved via the GraphQL mutation are still `isResolved:false`). Observed on openregister#1353 (prior pass replied to 13/17 findings before stopping; continuation finished the remaining 4 + ran the missing batch resolve for all 17).
- **Stop** → end the skill run for this PR. In batch mode, remove it from `{PR_LIST}`; if `{PR_LIST}` is now empty, stop entirely.
- **Continue anyway** → note "no new activity — re-review requested explicitly" in the analysis brief; proceed to Step 10.

### Auto-mode default

When `auto-mode` is active (`<system-reminder>Auto Mode Active</system-reminder>` in context), do NOT stop silently — pick **Resolve threads only** when `{N_UNRESOLVED} > 0` and acknowledgements exist; otherwise pick **Stop** and report. Re-spawning analysis subagents on unchanged code is never the right auto-mode action.

---

## Parse commit messages for resolution signals

(Only reached if the early-exit gate did NOT stop the run.)

**Parse commit messages as the primary signal for addressed issues.** Scan the body
of each commit in `{NEW_COMMITS}` for explicit references to prior feedback (reviewer
names, numbered fix lists, phrases like "responds to review", "addresses comment",
"per review"). Build an initial `{LIKELY_RESOLVED}` set from these matches.
Thread replies are supplementary — authors frequently push a complete fix commit
without replying to any individual comment threads, so commit messages are the more
reliable source of truth for what was addressed.

---

## Verify author claims against the head SHA

**Author commit messages and PR-level comments are signal, not truth.** Each
`{LIKELY_RESOLVED}` entry must survive a verification pass before being moved into
`{ADDRESSED}` and treated as fixed in the analysis brief.

When the author writes "addressed in commit X by changing line Y" / "matchKind is now
persisted at line N" / "the guard now rejects … at L142" / "moved the strip into method
Z" — DO NOT take the citation at face value. Read the file at the head SHA and confirm:

```bash
gh api repos/{OWNER}/{REPO}/contents/{PATH}?ref={HEAD_SHA} --jq '.content' | base64 -d \
  | sed -n '{LINE_MINUS_5},{LINE_PLUS_15}p'
```

Then verify three things, every time:

1. **The line cited contains what the author says it contains.** DD #147 Round 4: author
   claimed `ConsentService::buildConsentData:147` persisted `matchKind` — line 147 was
   actually a `$this->logger->info()` context array. The literal `'matchKind' => ...`
   appeared in both the logger call and the save call, and the author confused them.
   Read the surrounding code, not just the cited line in isolation.

2. **The change is on the *live* code path, not dead code.** A new method / new field /
   new guard that no caller invokes is no fix at all. For every claimed fix, grep for
   callers: `grep -rn "<method>" lib/ tests/`. A guard added to `protected function
   guardX()` with zero call-sites is a 🔴 — file the finding as "fix doesn't run on the
   reported attack path."

3. **The fix doesn't move the bug rather than closing it.** Watch for the pattern: a
   loud failure (4xx, exception, broken UI) becomes a silent inertness (carve-out
   never triggers, guard never fires, field stays at default). The author and CI both
   see green; the spec is silently broken. Common shapes: comparing `$x === null`
   when the relevant value is `''`, gating off a field the rest of the code never
   sets, "fix" that fires only when the new conditional itself is impossible.

If any of the three checks fails, the entry stays in `{STILL_OPEN}` and the analysis
brief surfaces the failed-verification reason explicitly (so the next comment can cite
the gap precisely instead of restating the original finding).

---

## Fetch review thread node IDs

**Github only.** Codeberg/Gitea/Forgejo and GitLab use comment-id-based resolution (no separate thread node); skip this step on those platforms — Step 24 uses `{ALL_PRIOR_COMMENTS}` built per [codeberg-thread-resolve.md](codeberg-thread-resolve.md) Step 1 instead.

```bash
# Review thread node IDs + top-level comment author (needed for Step 24 author-split)
gh api graphql -f query='
{
  repository(owner: "{OWNER}", name: "{REPO}") {
    pullRequest(number: {PR_NUMBER}) {
      reviewThreads(first: 50) {
        nodes {
          id
          isResolved
          comments(first: 1) {
            nodes { databaseId author { login } }
          }
        }
      }
    }
  }
}'
# Store as {THREAD_NODE_MAP}: comment databaseId → {thread_node_id (PRRT_...), top_comment_author}
# Step 24 uses top_comment_author to split {ADDRESSED} into {RESOLVED_SELF} / {RESOLVED_OTHER}.
```

Store results as `{PREV_REVIEW_COMMENTS}`, `{PREV_REVIEW_VERDICT}`, `{COMMITS_SINCE_REVIEW}`.

---

## Branch-protection quirk: `dismiss_stale_reviews_on_push`

ConductionNL ruleset on `development` (and several other branches across `openregister`, `openconnector`, …) has `dismiss_stale_reviews_on_push: true` in its `pull_request` rule. Each push from the author flips `reviewDecision` from `CHANGES_REQUESTED` to `null` — **not** `APPROVED`. The inline comments stay (and stay marked resolved), but the PR sidebar reads "Review required" until a fresh verdict is submitted.

**Detection signal**: on a re-review, `reviewDecision == null` after the author pushed a commit since `{LAST_REVIEW.submitted_at}` means the prior verdict was wiped by the ruleset — not that the author resolved threads. Always submit a fresh verdict on every re-review where there's a new commit.

**Dismissed-by-push vs explicit dismiss**: a review's `state == DISMISSED` with a non-empty `dismissed_review` event in the issue timeline came from the ruleset auto-dismiss. The inline threads it owns are typically auto-resolved by GitHub when `state == DISMISSED` (separate from the `dismiss_stale_reviews_on_push` flag). Fetch `isResolved` before running the resolve mutation — they may already be done. A fresh APPROVE does NOT auto-resolve threads.
