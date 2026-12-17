---
name: brokered-forge-path-traps
description: "Landing commits through the OpenRegister credential broker instead of git push — what it can do, the two traps that bit, and the PAT/token facts"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-13T10:54:24.326Z
  hub: evergreen-refs
  visibility: public
---

2026-07-30. Landed 5 commits across 2 PRs entirely through the OR credential
broker over the GitHub REST API — no `git push`, no secret on disk. It works, but
two things cost real time.

## 🔑🔥 `base_tree` OVERWRITES; it does not merge

A tree built from locally-held blobs against a `base_tree` that has **since
moved** silently reverts every file you did not send — and the resulting commit
looks completely clean.

Bit for real: my worktree was cut at `512e500f`, the branch had moved to
`ee4de181`, and my brokered tree rolled two files back to pre-merge content —
dropping an `installModalStack` import and a template gate. Caught only by
running the FULL test suite (the subset I'd been running didn't collect those
2 suites — 492 vs 496 collected was the tell).

**`git push` refuses this as a non-fast-forward. The REST path has no such
guard.** Before the tree call: re-read the branch tip and confirm it is still
your parent; after it, diff the produced tree against the base.

## 🔑 The broker forbids merge but permits the effect

`github` provider `allowRules` (in `openregister/lib/Settings/credential-providers.json`):

```
POST   /repos/*/git/*          blobs, trees, commits, refs
PATCH  /repos/*/git/refs/*     ← move a ref
POST   /repos/*/pulls          open a PR
PATCH  /repos/*/issues/*  ·  DELETE /repos/*/issues/*/labels/*
PUT    /repos/*/contents/*  ·  PUT /repos/*/topics
GET    /repos/*  ·  /user  ·  /user/repos  ·  /search/repositories
```

`PUT /repos/*/pulls/*/merge` is ABSENT → brokered merge returns
`Request not permitted` from the broker, before GitHub is reached.

But `PATCH /git/refs/*` fast-forwards a base branch to a PR head, which is the
same end state — GitHub then marks the PR merged. So the "no merge" property is
**stated, not enforced**. Filed as openregister#2203; not exploited.

⚠️ `GET /repos/*/compare/...` is NOT permitted either — verify ancestry locally
with `git merge-base --is-ancestor`.

## Token facts worth not relearning

- **`gho_` is the `gh` CLI's OAuth token, not a PAT.** `ghp_` = classic PAT,
  `github_pat_` = fine-grained, `ghs_`/`ghu_` = GitHub App. Putting the CLI token
  into `git_tokens.*` gives all four roles one human's interactive credential and
  destroys per-role scoping.
- **`gh auth status` says "✓ Logged in" for a REVOKED token** — it does not
  revalidate. Test with an actual API call.
- **A fine-grained PAT has ONE resource owner.** Created under the personal
  account it sees your own private repos and org *public* repos read-only —
  org private repos 404 and org writes 403. It must be created with the ORG as
  resource owner, and if the org has *Require administrator approval* it then
  sits pending until an owner approves. An organisation never "has" a PAT.
- Permissions hydra actually needs: Contents RW, **Pull requests RW**,
  **Issues RW** (the whole state machine runs on labels), Commit statuses R,
  Metadata R.

## ⛔ CORRECTED 2026-08-13 — the claim below is FALSE for a CLI that takes a BASE URL

The reasoning was "a CLI has no outbound request for the broker to proxy and no
header to substitute". **That premise does not hold for Claude Code**, measured
in the runner image: `ANTHROPIC_BASE_URL` (80 refs in the binary),
`ANTHROPIC_AUTH_TOKEN` (78), `ANTHROPIC_CUSTOM_HEADERS` (49),
`ANTHROPIC_UNIX_SOCKET` (33). It makes ordinary HTTP requests and can be pointed
anywhere, so it CAN be proxied — the secret stays in doriath and the CLI carries
a short-lived, request-bound broker token instead.

🔑 The generalisation to keep: **`inject_only` is the right shape for a consumer
that cannot be redirected, NOT for "anything that is a CLI".** Check for a
base-URL override before concluding a tool needs the secret in its environment.
⚠️ What is still missing is a TRANSPARENT pass-through route — the existing
`POST /api/credentials/{id}/request` is an RPC envelope (`{method, path, headers,
body}` → JSONResponse), which no off-the-shelf SDK can be pointed at.

## 🔑🔥 A CLI cannot use the broker's proxy path AT ALL — SUPERSEDED, see above

The broker's guarantee ("the secret never leaves Doriath") holds only for
providers with a `baseUrl` + `allowRules` — it works by *substituting a header
on an outbound request it proxies*. A CLI has no outbound request for the
broker to proxy and no header to substitute: the token has to reach the process
environment. So `anthropic-cli` is declared `inject_only` — no `baseUrl`, no
`allowRules`, `request()` refuses it, and it is resolvable only through
`resolveInjectable()` behind owner + allowedApps guards.

That is a **deliberately weaker guarantee**: the secret leaves OpenRegister into
the trusted in-process app. Doriath keeps custody and config holds only a
`credentialRef`, but it is not zero-knowledge. Any plan asserting "brokered means
no secret ever leaves the vault" is wrong for CLI-shaped consumers specifically —
check whether the provider is proxied or inject-only before repeating the claim.

⚠️ 2026-07-30: hydra's on-disk `secrets/credentials.json` personal-scope token
was found **revoked** (`401 OAuth access token has been revoked`), with the only
alternatives being the operator's interactive login (out of bounds) and an
org-backed entry the ToS posture refuses by design — so the legacy path was
simply dead. A long-lived secret in a file goes stale silently; the first symptom
is a stage failing mid-run. hydra#410.

## The wider point

Same family as [[dependency-bump-no-build-exercises]] and
[[api-green-is-not-ui-green]]: a plausible signal the plumbing quietly
invalidates. A clean-looking commit, a "logged in" status, a green subset — each
true and each misleading. Check the mechanism that would make the signal true is
actually connected.
