# Codeberg / Forgejo Thread Resolution

The procedural source for Step 24 on Codeberg/Gitea/Forgejo. Github has its own `resolveReviewThread` GraphQL flow in [post-inline-comments.md](post-inline-comments.md) "Resolve prior threads"; GitLab uses `PUT projects/.../merge_requests/{N}/discussions/{id}?resolved=true`. This file owns the Codeberg path end-to-end.

**Canonical auth + cookie setup:** <https://codeberg.org/Conduction/.github/raw/branch/main/docs/claude/codeberg-auth-setup.md>. When this doc diverges from the canonical, the canonical wins — fetch with `curl -sL <url>` if in doubt.

---

## Why this is a custom flow

Codeberg/Gitea/Forgejo's v1 REST API exposes `resolver` + `resolved_at` on `PullReviewComment` for **reading** only — there is no setter endpoint. The web UI's "Gesprek oplossen" / "Resolve conversation" button posts a form to `POST /<owner>/<repo>/issues/resolve_conversation` (body `action=Resolve&comment_id=<id>`). That endpoint authenticates with the user's browser session cookies, **not** the API token Hydra / `tea` use.

Thread resolution on Codeberg is **hygiene, not a merge gate** (see [git-host.md](git-host.md) §3.8). APPROVE alone suffices for merge. The cookie flow below closes the visual loose-end in the PR sidebar — worthwhile, but not blocking.

**Mandatory on every re-review with non-empty `{RESOLVED_SELF}`.** Do not skip silently because "no API exists" and do not wait for the user to ask "please resolve those threads." The cookie flow IS the API on this platform; surfacing it is part of the standard re-review verdict, not an opt-in. When `{RESOLVED_SELF}` is empty (every addressed thread belongs to a co-reviewer), skip the cookie prompt — Step 4's `POST /issues/{N}/comments` acknowledgment is enough; there is nothing to resolve on our behalf.

---

## Cookie reference

Verified empirically against `Conduction/openregister` and `Conduction/hydra` (2026-06-02 → 2026-06-08, 18+ successful POSTs in a row). Codeberg uses different names than vanilla Forgejo / Gitea:

| Cookie | Lifetime | Purpose | Rotation |
|---|---|---|---|
| `cb_sessionid` | Browser session | Codeberg session ID (NOT `i_like_gitea`) | **Fastest** — observed to rotate within days |
| `persistent` | Weeks / months | "Remember me" token — actually authenticates | Stable across weeks |
| `techaro.lol-anubis-auth` | ~7 days (JWT `exp`) | Anubis anti-bot JWT — without it, request → challenge page | ~7 days |
| `x-robot-challenge-2` | Session | Secondary Anubis marker (literal value `passed`) | Stable when present |

**Three-cookie shortcut**: `/issues/resolve_conversation` accepts POSTs with just `cb_sessionid + persistent + x-robot-challenge-2` (no Anubis JWT). Verified 18 POSTs in a row across multiple PRs on 2026-06-05 and 2026-06-08. Try the POST with whatever cookies the user provides; escalate to Anubis only if 303 persists. On `HTTP 303 → /user/login`, the stale cookie is almost always `cb_sessionid` first — ask for that one before requesting all four.

**No `_csrf` required** — `/issues/resolve_conversation` is the exception. Other Codeberg form endpoints do require CSRF.

**Cookie names are Codeberg-specific** — vanilla Forgejo/Gitea uses `i_like_gitea` instead of `cb_sessionid`. If you ever talk to a self-hosted Forgejo, re-verify the cookie name (open DevTools → Cookies).

---

## Step 1 — list all unresolved prior comments across every review

Codeberg does NOT batch all of a reviewer's inline comments into one endpoint — they live under each individual review (one per `POST /reviews` call). A reviewer who did REQUEST_CHANGES, then COMMENT, then APPROVED on the same PR has three separate `review_id`s with separate `/reviews/{id}/comments` lists. **Walk every review on the PR** (not just `{LAST_REVIEW_ID}`, and not filtered by `r['user']['login']` either — the author-split rule below partitions by comment author, and co-reviewer threads must be visible for the reply-only pass to work). Today's fix commit may legitimately have addressed findings from a 3-reviews-ago pass or from a co-reviewer's earlier comments.

```bash
TOKEN=$GIT_TOKEN  # or: $(grep -E "^\s*token:" ~/.config/tea/config.yml | head -1 | awk '{print $2}')
BASE="https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}"

# 1. List every review on the PR (any author, any state — REQUEST_CHANGES, APPROVED, COMMENT)
REVIEW_IDS=$(curl -s -H "Authorization: token $TOKEN" "$BASE/reviews" \
  | python3 -c "
import json, sys
print('\n'.join(str(r['id']) for r in json.load(sys.stdin)))")

# 2. For each review, list its inline comments + resolution state + comment author
for rid in $REVIEW_IDS; do
  curl -s -H "Authorization: token $TOKEN" "$BASE/reviews/$rid/comments" \
  | python3 -c "
import json, sys
for c in json.load(sys.stdin):
    state = 'RESOLVED' if c.get('resolver') else 'open'
    author = c.get('user', {}).get('login', '?')
    print(f\"{c['id']}\t{state}\t{author}\t{c['path']}:{c.get('line') or c.get('original_line','?')}\t{c['body'][:80]!r}\")"
done
```

Then split by code state, not by API state:

- `{ALL_PRIOR_COMMENTS}` — every comment id from the loop above with `resolver == null`.
- `{ADDRESSED}` — subset where the finding text has been addressed by `{HEAD_SHA}` (verify per [re-review-context.md](re-review-context.md) "Verify author claims against the head SHA" — check that the cited line at HEAD shows the fix, not just that the author claimed it).
- `{STILL_OPEN}` — the remainder; these stay unresolved as REQUEST_CHANGES blockers.

**Author-of-comment split (mandatory).** Partition `{ADDRESSED}` by `c['user']['login']`:

- `{RESOLVED_SELF}` — comments authored by `{CURRENT_USER}`. These get the cookie-form resolve POST below.
- `{RESOLVED_OTHER}` — comments authored by anyone else (co-reviewer, other maintainer, PR author when we're not them). These get a top-level acknowledgment comment (Step 4 below) and stay unresolved so the original commenter or PR owner can click Resolve.

The verdict logic then applies: APPROVE → resolve `{RESOLVED_SELF}` and reply-only on `{RESOLVED_OTHER}`; REQUEST_CHANGES → same treatment of `{RESOLVED_SELF}` / `{RESOLVED_OTHER}`, and leave `{STILL_OPEN}` open. See [SKILL.md](../SKILL.md) Step 24 for the rule's rationale (Remko 2026-09-03 after keepiq #599–601 + nextcloud-vue #936).

Common shape: a recent APPROVE-by-author after an earlier REQUEST_CHANGES with substantive findings. The earlier review's `dismissed: true` flag does NOT propagate to its inline comments — `dismissed` only flips the verdict's contribution to `reviewDecision`, not the per-comment `resolver`. Always check `resolver` per comment, never trust dismissal at the review level.

---

## Step 2 — propose the cookie flow to the user

Probe for the persistent-storage helper first to keep the user out of DevTools when possible:

```bash
[ -f ~/.codeberg-cookies.age ] && echo "encrypted-cookies-present" || echo "no-persistent-storage"
```

⚠️ **`cb-cookies-load` cannot run from Claude's Bash.** `age -d` reads the SSH key file directly and prompts for the passphrase via `/dev/tty`. Claude's Bash is non-interactive — decryption fails with `failed to obtain passphrase`. The exported `$CB_COOKIES` IS inherited by child shells launched from the user's terminal, so the smoothest workflow is: user runs `cb-cookies-load` in their terminal, then launches `claude` from that same terminal.

⚠️ **A successful `cb-cookies-load` does NOT mean the cookies are still valid.** The helper decrypts and exports `$CB_COOKIES` regardless of whether the contents are current. The only test that matters is the POST itself. Any `HTTP 303` from `/issues/resolve_conversation` = stale cookies, regardless of how they were loaded.

### Path A (default) — Claude drives the resolve loop

Ask the user to either:

- **(a)** run `cb-cookies-load && echo "$CB_COOKIES"` in their terminal and paste the single-line value, or
- **(b)** paste cookie values from DevTools directly.

Build the `Cookie:` header inline in the bash call and POST each resolve. Cookie values land in the chat transcript; mention the trade-off once when asking. Use inline `-H "Cookie: ..."` and avoid exporting `CB_COOKIES` to the env so the value doesn't outlive the call.

**DevTools paste format**: cookies arrive as a tab-separated table, not name=value pairs. Columns are: `name`, `value`, `domain`, `path`, `expires`, `size`, `HttpOnly`, `Secure`, `SameSite`, `Partition Key`, `Cross Site`, `Priority`. The first two whitespace-separated tokens per line are name + value — extract those two columns programmatically and assemble the `Cookie:` header inline. Don't ask the user to re-format.

### Path A-fallback — hand the user a pasteable script

Only when the user explicitly asks to run it themselves.

### Path B — no persistent storage

Link the setup doc and offer two follow-ups:

- One-time setup (~5 min): <https://codeberg.org/Conduction/.github/raw/branch/main/docs/claude/codeberg-auth-setup.md#step-11--optional-web-session-cookies-for-pr-thread-resolution>. Then every future Codeberg re-review reduces to Path A.
- Paste cookies once for this session only. Extract from a logged-in Codeberg browser tab via DevTools → Application/Storage → Cookies → `https://codeberg.org`. Join into `cb_sessionid=...; persistent=...; x-robot-challenge-2=passed` (Anubis JWT optional — see three-cookie shortcut above).

### Path C — user declines the cookie flow

Skip resolution entirely. Surface in the Step 25 verdict body that N threads remain unresolved on the sidebar but do not block merge (Codeberg has no `required_review_thread_resolution` gate). Don't escalate or abort the verdict.

### 303 recovery

`HTTP 303 → /user/login` on a resolve POST = cookies are stale. Ask for fresh `cb_sessionid` from a logged-in browser DevTools tab and POST again; do not ask the user to run `cb-cookies-refresh`. Do NOT block on "all four cookies must be present" — try the POST with whatever is provided. `cb_sessionid` is the cookie that rotates fastest, so it's almost always the cause when one cookie is stale.

⚠️ Treat all four auth cookies as a password. Never persist them to memory, transcripts, or any unencrypted file. Use only in-session shell variables and `unset CB_COOKIES` when done.

---

## Step 3 — resolve each thread in `{RESOLVED_SELF}`

Only iterate `{RESOLVED_SELF}` (comments authored by `{CURRENT_USER}`). Threads in `{RESOLVED_OTHER}` go through Step 4, not this loop.

```bash
# $CB_COOKIES is already set (via cb-cookies-load output or pasted-and-exported)
for id in {RESOLVED_SELF_COMMENT_ID_1} {RESOLVED_SELF_COMMENT_ID_2} ... ; do
  http=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
    -H "Cookie: $CB_COOKIES" \
    -H "User-Agent: Mozilla/5.0" \
    -H "Referer: https://{HOST}/{OWNER}/{REPO}/pulls/{PR_NUMBER}/files" \
    -d "action=Resolve&comment_id=$id" \
    "https://{HOST}/{OWNER}/{REPO}/issues/resolve_conversation")
  echo "resolve $id -> http=$http"
  sleep 0.3
done
```

Expected per call: `HTTP 200` with empty body.

- `HTTP 302/303 → /user/login` — cookies are stale. Ask for fresh `cb_sessionid` (see 303 recovery above).
- `HTTP 403` — CSRF check unexpectedly fired (rare on this route). Re-extract the `persistent` cookie.

Sleep ~300ms between requests to stay polite (no rate limit observed at this volume).

## Step 4 — reply-only on `{RESOLVED_OTHER}`

For every comment whose author is NOT `{CURRENT_USER}`, post a top-level acknowledgment comment on the PR (Codeberg's `/pulls/{N}/comments` inline-reply endpoint returns 405 — use the issue-comment endpoint instead per `reference_codeberg_reply_endpoint`).

Persist the Step 1 split output as `/tmp/resolved_other.json` (a JSON array of `{cid, author}` objects — same shape as the GitHub path uses in [post-inline-comments.md](post-inline-comments.md) Step 3) and stream it through `jq`:

```bash
# /tmp/resolved_other.json shape: [{"cid": 18483524, "author": "bbrands02"}, ...]
jq -r '.[] | [.cid, .author] | @tsv' /tmp/resolved_other.json \
  | while IFS=$'\t' read -r cid author; do
  # Null-safe @mention: Gitea/Codeberg's user.login is not nullable the way GitHub's
  # Actor.login is, but the JSON key can be missing on a deleted-user thread — guard
  # the same way so the reply body never renders "@null" or "@".
  if [ -z "$author" ] || [ "$author" = "null" ]; then
    mention="the original commenter"
  else
    mention="@$author"
  fi
  http=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
    -H "Authorization: token $TOKEN" \
    -H "Content-Type: application/json" \
    -d "$(jq -n --arg body "✅ Addressed comment #${cid} in {SHA[:7]}: {one-sentence explanation}. Leaving open for ${mention} or the PR owner to resolve." '{body: $body}')" \
    "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/issues/{PR_NUMBER}/comments")
  echo "ack reply for $cid (author=$author) -> http=$http"
  sleep 0.3
done
```

Notes:

- Use the ORIGINAL commenter's login in the `@mention` — that's the sign-off Remko's rule preserves.
- Null-author fallback prints `the original commenter`; see the identical guard in [post-inline-comments.md](post-inline-comments.md) Step 3.
- `jq -n --arg body ... '{body: $body}'` escapes the body string safely — without it, quotes and backticks in `{one-sentence explanation}` would corrupt the JSON payload.
- Rate-limiting: `/issues/{N}/comments` is comment-tier (6/5min, 9/10min, 16/30min per `reference_codeberg_comment_ratelimit`). Batch of ≤6 replies fits in one tier; larger batches need `sleep 60` after every sixth call.
- The reply is a top-level issue comment, not an inline reply on the review thread — Codeberg has no working inline-reply endpoint. That's fine: the original commenter still sees the notification and can click Resolve on the sidebar thread themselves.
- Do NOT run Step 3's resolve POST on `{RESOLVED_OTHER}` ids. Even though the cookie flow would succeed (Wilco has push access on ConductionNL repos), that resolve misrepresents the co-reviewer's sign-off — the whole point of the split.

---

## Step 5 — verify

Re-walk every review on the PR (same `$REVIEW_IDS` loop as Step 1, no author pre-filter) — comments freshly resolved by Step 3 live under their owning review, so a single-`{LAST_REVIEW_ID}` query would miss stragglers under older reviews.

```bash
for rid in $REVIEW_IDS; do
  curl -s -H "Authorization: token $TOKEN" \
    "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/reviews/$rid/comments" \
  | python3 -c "
import json, sys
for c in json.load(sys.stdin):
    if c.get('resolver') is None:
        print(c['id'])"
done
```

The expected residual = `{RESOLVED_OTHER}` ∪ `{STILL_OPEN}`. Both are unresolved by design:

- `{RESOLVED_OTHER}` — addressed but owned by a co-reviewer; they got a reply and await author-of-comment resolution.
- `{STILL_OPEN}` — REQUEST_CHANGES blockers.

Anything in the union MINUS `{RESOLVED_OTHER}` ∪ `{STILL_OPEN}` is a Codeberg-side failure — surface to the user but do not abort the verdict; on Codeberg an unresolved thread doesn't block merge. Add a line to the Step 25 verdict body listing the still-unresolved IDs so the maintainer can resolve them manually if they care. Do NOT include `{RESOLVED_OTHER}` in that surfaced list — those are known-unresolved-by-design; naming them as "failures" would confuse the maintainer.

**Silent HTTP 200 on wrong ID** — Step 3 accepts an issue-comment-ID and a review-comment-ID as same-length integers and returns HTTP 200 either way. Only the review-comment-ID actually resolves anything. The verify pass above is the ONLY reliable way to distinguish "resolved" from "silent no-op":

- **Review-comment-ID** (correct target) — the `id` field from
  `GET /api/v1/repos/{O}/{R}/pulls/{N}/reviews/{REVIEW_ID}/comments`, e.g. `18483524`.
- **Issue-comment-ID** (wrong target — silent no-op) — the number in the verdict-body
  comment's `html_url` like `.../pulls/{N}#issuecomment-18483530`. These live in a
  separate ID space; Step 3's endpoint accepts them, responds 200, and changes nothing.

Same-length integer, silent HTTP 200 or HTTP 500 depending on which one you pass. Do NOT trust "HTTP 200 = resolved" — always re-GET the review-comments listing and assert `resolver.login == user`. If `None`, the ID was wrong (not a rate limit).

---

## Inline-comment POST — field-name variance by file type

Not part of the resolve flow, but relevant when preparing the Step 23 payload that produces the comments you'll later resolve.

Codeberg's `POST /repos/{O}/{R}/pulls/{N}/reviews` with `comments[].new_position` works cleanly for `.php` and `.vue` files but returns **HTTP 500 with an empty body** (`{"message":"","url":"…/api/swagger"}`) on `.json` files (Postman collections, i18n catalogs, package.json). Same numeric line, same in-hunk placement, same payload shape everywhere else — only the field name changes.

**Recovery** — on HTTP 500 empty-message from `POST /reviews`:

1. Swap `comments[].new_position` → `comments[].position` on the `.json` targets only. Same value, different key.
2. Before re-posting, DELETE any test-review stubs the first attempt created (`DELETE /repos/{O}/{R}/pulls/{N}/reviews/{id}`) so the batch doesn't double-post inline comments on the retry.

Observed across 5 opencatalogi PRs in July 2026. Not documented in git-host.md §3.6 because the field name mostly holds; this is a Codeberg-specific quirk on JSON payloads.

---

## Rate-limit safety when batch-resolving

The Codeberg comment-API rate-limit (6/5min, 9/10min, 16/30min per
`reference_codeberg_comment_ratelimit.md`) applies to comment POSTs and is a real risk on
big batches. **It does NOT bind on `POST /reviews` inline-comment batching** — a full
review submission (verdict body + all `comments[]` inline comments) is ONE HTTP request
regardless of comment count. Prefer the batched review shape over N per-comment POSTs
whenever the finding set fits into a single review. Confirmed on `nv-vue#72` (5 inline +
APPROVE, HTTP 200, id 1542464) and `openbuild#96` (12 inline + REQUEST_CHANGES, HTTP 200,
id 1542467) — 2 API calls total for 17 comments.

The resolve loop in Step 3 above is per-comment and DOES count against the rate limit
(the resolve endpoint is form-posted per comment_id, no batch shape). Keep the 300ms
sleep between iterations; at ~1 req/s the limit tiers don't fire.

## Cookie shortcut confirmed (no CSRF, no Anubis JWT)

Empirically verified across 7 threads on opencatalogi PRs #80 + #85: the Step 3 resolve
POST works with **just** the cookies listed in the Cookie reference above
(`cb_sessionid` + `persistent` + `lang` + `x-robot-challenge-2=passed` +
`x-robot-challenge-berlin=passed`). No `_csrf` token needed — do NOT scrape the diff
page HTML looking for one. No Anubis JWT challenge either — the `x-robot-challenge-*`
cookies from the user's paste are sufficient. Confirms and extends
`reference_codeberg_resolve_anubis_optional.md`.

---

## Step 6 — cleanup

Tell the user (or run yourself if they used Path B paste):

```bash
unset CB_COOKIES
# If you wrote any /tmp helper files containing cookies, rm them here too.
```

**If recovery from a 303 required DevTools paste, suggest `cb-cookies-refresh` once cleanup is done** so the encrypted store at `~/.codeberg-cookies.age` picks up the fresh `cb_sessionid` and the next session's `cb-cookies-load` returns working values. Skipping this step means the next re-review hits the same 303 and forces another DevTools detour. Frame it as a hint, not a blocker — the resolves on this PR already succeeded.

```bash
cb-cookies-refresh
# then paste the same single-line cookie string at the prompt
```
