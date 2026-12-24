---
name: pr-merge-authority
description: Rules for which PRs may be admin-merged without user review; covers markdown-only PRs and apps not yet in production
originSessionId: dd8520b9-7abd-4b95-9267-39346f76b5f7
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
When opening PRs in Conduction repos, apply these merge-authority
rules before invoking `gh pr merge --admin`:

## Always safe to admin-merge

**Markdown-only PRs.** If the diff touches ONLY `.md` files (specs,
ADRs, READMEs, openspec changes, docs), admin-merge without waiting
for review. The user trusts agent judgement on docs.

## Apps not yet in production (admin-merge OK regardless of content)

These apps can be admin-merged even when the diff includes code,
because they have no production deployments yet:

- decidesk
- mydash
- larpingapp
- softwarecatalog
- procest
- pipelinq

For these six, code PRs (Vue/PHP/migrations) MAY be admin-merged.

## Apps in production (await user review for non-doc changes)

These apps DO have production deployments and require user review
before merging non-markdown code:

- openregister
- opencatalogi
- openconnector
- docudesk

For these four, OPEN the PR and stop. Wait for explicit user approval
before `gh pr merge --admin`. Markdown-only PRs in these repos remain
admin-mergeable per the first rule.

## Library / factory repos

- nextcloud-vue (`@conduction/nextcloud-vue`) — affects every consumer
  app at runtime. Treat as production: await review for non-doc PRs.
  (Updated 2026-05-10: user has been explicitly authorizing
  ncv admin-merges in a per-PR cadence — keep asking unless the
  authorization clearly covers the upcoming batch.)
- hydra — pipeline factory. ADR-only and docs-only PRs (anything under
  `openspec/architecture/`, `openspec/specs/`, `openspec/changes/`,
  or `docs/`) MAY be admin-merged without asking — user confirmed on
  2026-05-10: "hydra prs might be admin merge". Code changes
  (scripts/, images/, agents/, personas/) still wait for review.
- concurrentie-analyse (Specter) — internal; await review for code,
  but markdown OK.

## How to apply

1. Determine: does the diff touch any non-`.md` file? `git diff
   --stat origin/<base>...HEAD | grep -v '\.md'`
2. If diff is markdown-only → admin-merge after PR creation.
3. If diff includes code AND target repo is in the not-in-production
   list → admin-merge OK.
4. Otherwise → open the PR, paste the URL, ask user "OK to merge
   #N?" and stop.

## Rationale

The user's primary concern is breaking production. Markdown is
documentation; even bad spec docs don't break running apps.
Pre-production apps can absorb bad-merge cost (revert, redeploy)
cheaply because no users are hit. Production apps need a human eye
on every code change — agents are good but not perfect.
