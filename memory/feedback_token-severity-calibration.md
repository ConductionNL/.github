---
name: token-severity-calibration
description: Calibrate how loudly to flag a credential-in-config finding based on token prefix (gho_ = short-lived OAuth) and whether the repo is public or private.
originSessionId: a7772709-1d6d-419e-82cf-819ff472e1e8
metadata:
  type: feedback
  node_type: memory
  hub: hub_gates-measurement-errors
  visibility: public
---
When finding an embedded credential in `.git/config` or similar, check:

- **Token type.** `gho_` = GitHub user-to-server OAuth (often issued by `gh auth login`). `ghp_` = classic PAT, long-lived. `github_pat_` = fine-grained PAT with explicit expiry. `ghs_` = GitHub App server token, short TTL. `ghr_` = refresh token.
- **Actual TTL — verify, don't assume.** The "gho_ = short TTL" rule is misleading: gh-CLI-issued OAuth tokens routinely live for weeks/months without rotation unless you explicitly enforce it. Always probe with `curl -I -H "Authorization: token <tok>" https://api.github.com/user` and read `github-authentication-token-expiration` — **no header = no fixed expiry**.
- **Scope.** Read `x-oauth-scopes`. `repo + workflow` (gh CLI default) = full private-repo read/write **and** GitHub Actions modification across every repo the user has write access to. That is not bounded risk.
- **Leak surface.** A token in one local `.git/config` is bounded. A token in `~/.gitconfig` `[url ...].insteadOf` block silently rewrites every `https://github.com/` URL globally — far higher leverage, treat as immediate-rotation.

**Why:**
- 2026-04-23: I over-escalated on a `gho_` in a private repo's `.git/config`. User pushed back ("short-lived, private — chill") and I saved memory to flag calmly.
- 2026-05-10: I flagged calmly per that memory. User asked me to verify. Both `gho_` tokens were **still active** with no expiration header, full `repo,workflow,read:org,gist` scope, and one was in `~/.gitconfig` `[url].insteadOf` — leaking into every git op. The "calm" tone undersold the actual risk; "verify-and-rotate" would have been right from the start.

**How to apply:**
- Always run the API probe to check actual TTL and scopes before deciding tone — don't rely on prefix heuristics alone.
- `~/.gitconfig` `[url].insteadOf` with embedded token = always escalate; that's not a local leak.
- `gh auth logout` clears local cache but does **NOT** revoke server-side. True invalidation needs https://github.com/settings/applications → "Revoke access" on the OAuth grant (kills all tokens under it at once). Tell the user this explicitly when offering to "invalidate" a gh-CLI token.
- Never print or quote the token value itself.
