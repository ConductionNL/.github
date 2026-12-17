---
name: hydra-forge-config-never-crossed-container-boundary
description: "hydra's dev-run.sh validated secrets/.env then never sourced it, and no dispatcher forwarded HYDRA_FORGE — so every container talked to codeberg and sent the GitHub PAT there"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-07-28T10:42:04.680Z
  hub: hub_platform
  visibility: public
---

Three defects in one family (hydra#391, fixed `6f3a0f6c`): **configuration that
looks set on the host and is silently ignored inside the container.**

1. 🔑 `scripts/dev-run.sh` checked `secrets/.env` **existed and then never
   sourced it**. `orchestrate.sh` did `set -a; . secrets/.env`. So every setting
   — `HYDRA_FORGE`, `HYDRA_LABEL_PREFIX`, `CODEBERG_ORG` — was inert for dev
   dispatches while the pipeline path honoured them. Classic green-but-dead:
   the file is required, so its absence errors loudly, which *looks* like it's
   being used.
2. **No dispatcher forwarded `HYDRA_FORGE`** into the container, so
   `scripts/lib/forge-api.sh` fell back to its `codeberg` default. On a GitHub
   PR every in-container forge call went to Codeberg.
3. 🔥 **That sent the GitHub PAT to codeberg.org**, which rejected it *and
   echoed it back in the error body* → likely in Codeberg-side logs too. A
   credential disclosure, not just a failed call. Rotation tracked in hydra#394.

🔑🔥 **It failed silently into a VACUOUS REVIEW.** `hydra_prefetch_pr_context`
sent stderr to `/dev/null` and fell back to an empty diff, so the only symptom
was `diff=0L`. The stage then ran a full, expensive review against nothing and
would have emitted a confident verdict — indistinguishable from a clean pass in
the forge UI and in hydra.json. All three stages now refuse an empty/unfetchable
diff (applier's is sharpest: a GO on an empty diff waves through unread code).

Also: `_hydra_premerge_push_with_retry` did `git push origin HEAD` while the
throwaway `pr-branch` was checked out → resolved to `refs/heads/pr-branch`, ONE
shared remote ref taking every PR's premerge commit. Once it diverged, every
premerge push failed non-fast-forward and left branches DIRTY, reported only as
a WARN. The post-review push already used an explicit refspec; this path was
missed. ⚠️ Stray `refs/heads/pr-branch` (`8a8b619`) still on origin.

⚠️ `dev-run.sh` never called `refresh-current-session-token.sh` (only
`hydra-supervisor.sh` did). Claude Code rotates that OAuth token ~hourly and
credentials.json is read once at dispatch, so local runs died on a 401 reading
"revoked" when it was merely **expired**. Now wired in.

🔑 Personal-scope assertion works and its refusals are *substantively* right:
the refused `work` account answers "You've hit your **org's** monthly spend
limit" — genuinely organisation-backed. Never annotate an account `personal` to
unblock a run; that is the exact ToS violation the assertion exists to prevent.

See [[iptables-allowlist-dns-rotation-silent-drop]].
