> **Platform note.** Every `gh api` example below is the github form. For each call, see [git-host.md](git-host.md) for the gitlab / gitea (Codeberg/Forgejo) equivalent:
> - Reviews payload — §3.6 (inline shape: github `line`+`side`; gitea `new_position`+`old_position`; gitlab `position[new_path]`+`position[new_line]` + SHA triplet from `/versions`).
> - Submit verdict — §3.7 (gitlab has no REQUEST_CHANGES; map to `unapprove` + body note).
> - Replies to comments — §3.11 (different endpoints per platform).
> - Resolve threads — §3.8 (gitea has no v1 API setter; use the cookie-form `POST .../issues/resolve_conversation` per [codeberg-thread-resolve.md](codeberg-thread-resolve.md)).
> Use the per-platform substitution; the resolution-flow logic, FORBIDDEN handling, and re-query loop are the same on every host.

**For batch mode**: iterate over each selected PR in sequence. Run the full Step 23 + Step 25
loop for PR #1, then PR #2, etc. Do not post to all PRs simultaneously — sequential posting
makes it easy to catch a rejected payload (e.g. 422 on a bad line number) and handle it
before moving on.

## Stale-fetch guard

Step 4's metadata fetch can be 20+ minutes stale by the time the analysis subagent finishes and Step 23 starts. Re-run the per-platform head-SHA query once, just before the first `POST`, and ask for `state` / `merged` in the same call. Two checks, in this order:

**1. State re-check.** The PR may have merged or closed while the analysis ran.

- Still open → go to check 2.
- Non-open **and** no commits after `{lastReview.submitted_at}` → the PR is now `settled` under the Step 7 table. Set `{PR_MAP}[PR_NUMBER].lane = "settled"`, post **no** inline comments, skip the verdict entirely, and post one top-level closing comment (`POST /repos/{O}/{R}/issues/{N}/comments`) naming the findings as a follow-up rather than as blockers. Do not open a review object at all — a REQUEST_CHANGES on merged code cannot be acted on and a self-APPROVE on it is noise.
- Non-open **but** commits landed after the last review → `delta`, not settled. Post normally against the compare window.

**2. SHA drift.**

- If `head_sha == {PR_MAP}[PR_NUMBER].headSha` and the commits-count is unchanged → proceed.
- If either has moved → fetch the compare window (`compare(cached_head, new_head)`) and re-check every finding against the new diff. Drop any finding whose target file/line was modified or removed; reflag any finding whose mechanical-gate trigger is now resolved. Re-key `{COMMENT_URLS}` if the file/line shifted. Then proceed against the new SHA.

Cost of the extra fetch is one API call; cost of skipping is posting a finding that was already fixed in a commit landed during Step 19, or posting a blocking verdict on a PR that merged twenty minutes ago (portaliq#513, 2026-09-11).

**Recovery when a stale finding slipped through**: edit the inline comment via the per-platform PATCH from [git-host.md](git-host.md) §3.6 with a `✅ Resolved in <sha>` header (keep the original body below for the audit trail). Update the verdict body via the per-platform PUT (github: `PUT /repos/{O}/{R}/pulls/{N}/reviews/{id}`). The verdict `state` cannot be flipped via PUT — only the body. Do NOT submit a new review just to flip REQUEST_CHANGES → APPROVE if remaining 🟡 still hold the verdict under Strict mode.

**New findings**: post as a single COMMENT review payload (same as before):

```bash
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/reviews \
  --input /tmp/pr-{PR_NUMBER}-review.json \
  --jq '{id: .id, state: .state}'
```

JSON payload format per finding — see [comment-format.md](comment-format.md)
for body format. Use `{STRICTNESS_MODE}` to shape body wording:
- **Quick/Standard**: concise body, one paragraph max
- **Thorough/Strict**: full body with impact + suggested fix

**For pre-discussed findings** (`already_discussed_in` is non-empty): append a
blockquote at the end of the comment body before posting:

```markdown
> ⚠️ This concern was raised in merged PR #{N}: "{matched_text_excerpt}"
```

One line per matched PR if multiple. This surfaces the prior context directly in the
inline comment so the author sees it without needing to look up the history.

**Line number rules:**
- Only comment on lines in the diff (context or added lines)
- Verify: `grep -n "^@@" /tmp/pr-{PR_NUMBER}-diff.txt`
- If a target line is not in the diff, move to nearest hunk context line with a note

### Pre-flight hunk-range check (mandatory before POST)

The `POST /reviews` call rejects the ENTIRE payload with `422 "Line could not be resolved"` if any single `comments[i].line` sits outside a diff hunk. One bad line = every comment in the batch is discarded. Pre-flight avoids the round-trip.

Build the anchorable line set once per file, then filter every comment against it:

```bash
# For each file in the review payload, compute the set of new-file lines
# that are inside a hunk (context lines + added lines).
python3 - <<'EOF'
import json, re, sys
diff = open('/tmp/pr-{PR_NUMBER}-diff.txt').read()
per_file = {}  # path -> set of new-file lines that are anchorable
current_path = None
current_new = None
for line in diff.splitlines():
    if line.startswith('diff --git '):
        m = re.match(r'diff --git a/(.+?) b/(.+)', line)
        current_path = m.group(2) if m else None
        current_new = None
        per_file.setdefault(current_path, set())
    elif line.startswith('@@'):
        m = re.match(r'@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@', line)
        if m:
            current_new = int(m.group(1))
            # count context+added lines that follow, up to next @@ or diff --git
    elif current_new is not None and current_path is not None:
        if line.startswith('+') and not line.startswith('+++'):
            per_file[current_path].add(current_new); current_new += 1
        elif line.startswith('-') and not line.startswith('---'):
            pass  # removed line — not anchorable on new side
        elif line.startswith('\\'):
            pass  # "\ No newline at end of file"
        elif not line.startswith('diff'):
            per_file[current_path].add(current_new); current_new += 1

payload = json.load(open('/tmp/pr-{PR_NUMBER}-review.json'))
bad = []
for i, c in enumerate(payload['comments']):
    if c['line'] not in per_file.get(c['path'], set()):
        # Find nearest anchorable line to suggest
        candidates = per_file.get(c['path'], set())
        nearest = min(candidates, key=lambda x: abs(x - c['line'])) if candidates else None
        bad.append((i, c['path'], c['line'], nearest))
if bad:
    print("PRE-FLIGHT REJECTIONS:", file=sys.stderr)
    for i, p, l, n in bad:
        print(f"  comments[{i}] {p}:{l} — outside hunks (nearest anchorable: {n})", file=sys.stderr)
    sys.exit(1)
print("all comments anchor OK")
EOF
```

**Handling rejections** — for each `(index, path, wanted_line, nearest)`:

1. If `nearest` is within ±3 lines of `wanted_line`, re-anchor the comment to `nearest` and prepend a lead-in to the body: `_Anchored on line {nearest}; the target line {wanted_line} sits just outside the diff hunk._`
2. If `nearest` is farther OR `None` (file has no anchorable lines — usually means it's not really in the diff), drop the inline anchor and move the finding to the verdict body (PR-level).
3. Re-run the pre-flight script until it prints `all comments anchor OK`, then POST.

This is cheaper than the failed-POST round trip and gives a clean audit line in the eventual comment (`_Anchored on…_`) so the author isn't confused about why line N is the head of a comment aimed at line N+1.

**For re-review — reply to resolved threads:**

The reply endpoint takes the **PR number**, not just the comment id. The comment-fetch endpoint is `/pulls/comments/{id}` (no PR number) which is the source of confusion — using that form here returns 404.

```bash
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/comments/{PRIOR_COMMENT_ID}/replies \
  -X POST \
  -f body="✅ Resolved in {COMMIT_SHA[:7]}: {one-sentence explanation}"
```

Optional per-thread audit trail. Do this for comments in `{RESOLVED_SELF}` — the reply gives the author auditable context before the mutation flips `isResolved`. Skip when the verdict body already enumerates the resolutions thread-by-thread (a markdown table covers the same ground without per-thread spam). Do NOT reply to `{STILL_OPEN}` ones (they ARE the blockers) — that's a separate cadence. Threads in `{RESOLVED_OTHER}` get a mandatory ack reply via "Step 3 — reply-only on `{RESOLVED_OTHER}`" (with a hand-off `@mention`); do not use this "Resolved in" phrasing on them since we are NOT resolving those threads.

**Reply alone does NOT resolve the thread, and does NOT flip the PR verdict.** Reply state and review state and thread-resolution state are three independent things on GitHub. After replying you must (a) submit a fresh APPROVE / REQUEST_CHANGES review (Step 25) — this is what flips `reviewDecision` from `CHANGES_REQUESTED`; AND (b) call the `resolveReviewThread` GraphQL mutation (script below) — this is what marks `isResolved: true` on the PR sidebar. Skipping either leaves the PR looking like the findings are still outstanding.

Verify comments landed and capture html_urls for use in the Step 25 verdict body:
```bash
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/comments \
  --jq '[.[] | {id:.id, path:.path, line:.line, html_url:.html_url, body:.body[:60]}]'
```

Store the `html_url` of each new finding comment as `{COMMENT_URLS}` (keyed by finding title or ID). Pass these into Step 25 to build the linked verdict body.

## Resolve prior threads (re-review)

**This protocol runs on every re-review regardless of `{INLINE_COMMENT_COUNT}`.** ConductionNL rulesets enforce `required_review_thread_resolution: true` — an APPROVE verdict alone does NOT unblock merge if any thread is still `isResolved: false`. The verdict-body markdown links don't auto-resolve threads either. The GraphQL `resolveReviewThread` mutation is the only path.

**Three independent state fields**: reply state, review state (`reviewDecision`), and thread state (`isResolved`) are each settled by a different API call. Submitting APPROVE flips only `reviewDecision`. Posting a "Resolved in <sha>" reply flips nothing automatically. The GraphQL mutation is what flips `isResolved`.

**Author-of-thread rule (mandatory pre-split).** Before running the mutation, split every candidate thread by the author of its top-level comment: threads authored by `{CURRENT_USER}` go into `{RESOLVED_SELF}` and get the mutation; threads authored by someone else go into `{RESOLVED_OTHER}` and get an acknowledgment reply only (Step 3 below). Resolving a co-reviewer's thread misrepresents their sign-off — a resolved thread reads as "the commenter agrees this is addressed"; only they (or the PR owner as steward) can honestly click that. See [SKILL.md](../SKILL.md) Step 24 for the rule's rationale (Remko 2026-09-03 after keepiq #599–601 + nextcloud-vue #936).

### Step 1 — list unresolved threads with author

```bash
gh api graphql -f query='
query($owner:String!, $repo:String!, $pr:Int!) {
  repository(owner:$owner, name:$repo) {
    pullRequest(number:$pr) {
      reviewThreads(first:100) {
        nodes {
          id
          isResolved
          isOutdated
          path
          comments(first: 1) {
            nodes { databaseId author { login } }
          }
        }
      }
    }
  }
}' -f owner={OWNER} -f repo={REPO} -F pr={PR_NUMBER} \
  --jq '.data.repository.pullRequest.reviewThreads.nodes[]
        | select(.isResolved==false)
        | {tid:.id, cid:.comments.nodes[0].databaseId, author:.comments.nodes[0].author.login, path:.path}'
```

The `comments(first: 1)` slice returns the thread's top-level comment; `author.login` is the authorship signal Step 24 partitions on.

**Split into `{RESOLVED_SELF}` / `{RESOLVED_OTHER}`**:

- Cross-reference each `{cid, author}` pair against `{ADDRESSED}` (the set of prior findings verified as addressed by `{HEAD_SHA}` — built in the re-review analysis).
- Where `author == {CURRENT_USER}` → thread node id goes into `{RESOLVED_SELF}`.
- Where `author != {CURRENT_USER}` → thread goes into `{RESOLVED_OTHER}` (with `cid` retained for the reply POST).
- **Bot-authored threads** (`author.login` ends in `[bot]` or the login's `type: Bot`) appear in BOTH sets by design. Bots don't click Resolve, so run Step 3's reply POST first (audit trail), then run Step 2's `resolveReviewThread` mutation. This is the one and only case where the same thread gets both treatments.

### Step 2 — resolve `{RESOLVED_SELF}` per verdict

- **APPROVE verdict** (all prior findings addressed): resolve every thread in `{RESOLVED_SELF}`. Informational / process threads where the underlying concern is no longer live also resolve. Step 25 references `{RESOLVED_SELF}` ∪ `{RESOLVED_OTHER}` in the verdict body for traceability.
- **REQUEST_CHANGES verdict** (some prior findings still open): resolve only the threads in `{RESOLVED_SELF}`. Leave `{STILL_OPEN}` threads unresolved — they ARE the blockers. Reply-only on `{RESOLVED_OTHER}` (Step 3) regardless of verdict.

For a small set (≤20), inline the mutation in a bash loop:
```bash
for tid in <RESOLVED_SELF ids>; do
  gh api graphql -f query='mutation($id:ID!){ resolveReviewThread(input:{threadId:$id}){ thread{ isResolved } } }' -f id="$tid" --jq '.data.resolveReviewThread.thread.isResolved'
done
```

For a larger set, use the template at [resolve-threads.py](../scripts/resolve-threads.py) — write to `/tmp/resolve_threads.py` and `python3` it. The Python form avoids shell-escaping issues with GraphQL mutation strings when node IDs contain special characters.

### Step 3 — reply-only on `{RESOLVED_OTHER}`

For every thread whose top-level comment was authored by someone other than `{CURRENT_USER}`, post a per-thread acknowledgment reply and DO NOT resolve. Persist the Step 1 split output as `/tmp/resolved_other.json` (a JSON array of `{tid, cid, author}` objects) and stream it through `jq` to feed the loop — that way the format is explicit and the reader doesn't have to invent a colon-delimited convention:

```bash
# /tmp/resolved_other.json shape: [{"tid": "PRRT_...", "cid": 3923478472, "author": "bbrands02"}, ...]
jq -r '.[] | [.cid, .author] | @tsv' /tmp/resolved_other.json \
  | while IFS=$'\t' read -r cid author; do
  # Null-safe @mention: fall back to "the original commenter" for deleted/ghosted users
  if [ -z "$author" ] || [ "$author" = "null" ]; then
    mention="the original commenter"
  else
    mention="@$author"
  fi
  gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/comments/${cid}/replies \
    -X POST \
    -f body="✅ Addressed in {COMMIT_SHA[:7]}: {one-sentence explanation}. Leaving open for ${mention} or the PR owner to resolve."
  sleep 0.3
done
```

Notes:

- Use the ORIGINAL commenter's login in the `@mention`, not the current user.
- One reply per thread, not per finding — if multiple findings map onto one thread, combine them into one sentence.
- The reply endpoint takes the **PR number**, not just the comment id. `/pulls/comments/{id}` (no PR number) returns 404 here.
- Rate-limiting: replies are individual POSTs and count against per-repo comment limits. The `sleep 0.3` inside the loop keeps us at ~3 req/s, well below the abuse-rate threshold.
- Null-author fallback matters — GitHub's GraphQL `Actor.login` returns `null` when the original commenter's account has been deleted or ghosted, and `@null` is a real GitHub username. The `if [ -z ... ] || [ = "null" ]` guard prints `the original commenter` in that case.
- After Step 3 runs, `{RESOLVED_OTHER}` threads legitimately stay `isResolved: false`. Do NOT include them in Step 4's unresolved-count warning — they are unresolved by design (see verdict-body note at [SKILL.md](../SKILL.md) Step 24).

### Step 4 — verify

```bash
gh api graphql -f query='query($o:String!,$r:String!,$p:Int!){repository(owner:$o,name:$r){pullRequest(number:$p){reviewThreads(first:100){nodes{id isResolved}}}}}' \
  -f o={OWNER} -f r={REPO} -F p={PR_NUMBER} \
  --jq '.data.repository.pullRequest.reviewThreads.nodes | map(select(.isResolved==false) | .id)'
```

The expected residual set = `{RESOLVED_OTHER}` ∪ `{STILL_OPEN}`. Both are unresolved by design:

- `{RESOLVED_OTHER}` — addressed threads owned by a co-reviewer; they got a reply and await maintainer resolution.
- `{STILL_OPEN}` — REQUEST_CHANGES blockers (empty when the verdict is APPROVE).

Anything in the residual set MINUS `{RESOLVED_OTHER}` ∪ `{STILL_OPEN}` is a genuine failure (permission boundary, already-resolved race, dropped mutation). Only those trigger the recovery prompt below.

### FORBIDDEN — reviewer lacks `resolveReviewThread` permission

`resolveReviewThread` requires `write` (or `triage`) access on the repository. A user invited as a **reviewer** (collaborator with `read` access only, or external triager without permission to manage threads) gets the GraphQL error shape:

```
{"type":"FORBIDDEN","message":"<user> does not have the correct permissions to execute `ResolveReviewThread`"}
```

This is a common case for cross-org reviewers. Detect it specifically by checking for `"FORBIDDEN"` + `"ResolveReviewThread"` in the error response.

**Decision tree** when the FORBIDDEN error fires:

1. **Check the base branch's protection rules** via `gh api repos/{OWNER}/{REPO}/rulesets` (or branch protection API). If `required_review_thread_resolution: true` is NOT in force on `{BASE_REF}`, thread resolution does not block merge — log it but do not prompt the user:
   > "Note: lacking thread-resolve permission, but base `{BASE_REF}` does not require thread resolution. Proceeding without resolving the N prior threads — they remain unresolved on the PR sidebar but do not block merge."

   Add this line into the Step 25 verdict body for traceability (so the author / maintainer knows the threads are intentionally left open by a permissionless reviewer, not forgotten).

2. **If the base branch DOES require thread resolution**, AskUserQuestion:
   > "Cannot resolve N prior threads — `{CURRENT_USER} does not have the correct permissions to execute ResolveReviewThread` on `{OWNER}/{REPO}`. Base `{BASE_REF}` requires thread resolution to merge, so a maintainer will need to resolve them manually. Submit the verdict anyway, or abort?"
   >
   > **Submit anyway** (recommended on APPROVE — the maintainer can resolve in the UI; the verdict body lists the IDs) / **Abort**.

Either way, **do not retry the GraphQL call** — permissions don't change between two HTTP requests. Skip Step 4 (re-verify) for the FORBIDDEN case; the threads will remain `isResolved: false` and that's expected.

### Other resolution failures

**Recovery path — if the re-query returns > 0 for non-FORBIDDEN reasons** (race, dropped request, individual thread errors): do NOT silently continue. Warn the user immediately via AskUserQuestion:

> "N thread(s) could not be resolved — IDs: [list the IDs]. The PR remains blocked under `required_review_thread_resolution: true` until they are resolved manually or via the GitHub UI. Submit the verdict anyway, or abort?"

Options: **Submit anyway** (proceed to Step 25 with a top-level comment flagging the unresolved IDs) / **Abort** (stop without submitting the verdict; surface the IDs so the user can resolve them via the UI and re-run `/review-pr`).

### Exception — dismissed prior reviews

When a prior REQUEST_CHANGES review was *dismissed* (state `DISMISSED`, distinct from being superseded by a fresh APPROVE), GitHub appears to auto-resolve the inline threads that belonged to it. Always fetch thread `isResolved` state via the GraphQL query above before running the mutation — they may already be done. A fresh APPROVE does NOT auto-resolve threads, so the mutation is still required there.

### Optional — post acknowledgment replies before resolving

For thoroughness, reply to each resolved thread with a brief `"✅ Resolved in {SHA}: {one-sentence explanation}"` before running the mutation. This gives the author auditable per-thread context. Skip when the verdict body already enumerates the resolutions thread-by-thread (a markdown table in the verdict body covers the same ground without per-thread spam).

---

## Codeberg / Forgejo path

The full Codeberg/Gitea/Forgejo cookie-form resolve flow lives in [codeberg-thread-resolve.md](codeberg-thread-resolve.md) — five steps end-to-end (walk all reviews → propose flow → POST each resolve → verify → cleanup), plus the cookie reference, the three-cookie shortcut (`cb_sessionid + persistent + x-robot-challenge-2` works without Anubis JWT), DevTools-paste format, and 303 recovery.

Use that doc as the source. Step 24 of [SKILL.md](../SKILL.md) routes Codeberg/Gitea PRs there directly.
