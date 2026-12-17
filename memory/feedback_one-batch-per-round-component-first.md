---
name: one-batch-per-round-component-first
description: "Ruben 17 Oct 2026: library and app changes land as ONE integration batch per round (merge all lane branches once, full local suite incl. Playwright once, one admin-merged PR, one release), and matching goes component-first, not page by page; boards rendered from real components later"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-17T10:48:50.052Z
  visibility: public
---

Ruben, 17 Oct 2026 (screens round 12, AskUserQuestion answers):
1. **One batch per round.** Lanes push branches and report heads; they don't open PRs one by one. The coordinator (or an integration lane) merges every branch into one integration branch per repo and resolves conflicts once: one schema version bump per batch, so no serial schema order. Then one full local run (full jest/vitest, lint, docs, Playwright e2e under tools/heavy.sh), one admin-merged PR, one release, one app bump and one measuring round.
2. **Component-first.** Measure and fix nextcloud-vue components in isolation against their drawn specimen; a component fix improves every page and app that uses it. Page rounds then only check layout and config.
3. **Boards rendered from real components: later**, not now.
4. **Per screen on /screens:** the components the live app actually renders (from the app manifest), each component's own match status, and a reverse view (per component, every screen that uses it).

**Why:** Ruben felt CI held the work down. Measured, CI itself was 5-19 min per PR; the real cost was ~15 conflict loops in one evening (schema line, l10n catalogues, docs), the serial schema order, and an hour per release-bump-measure cycle. CI's e2e did catch three real regressions (#1734, #1742, #1736), so the batch keeps one local Playwright run.

**How to apply:** no per-PR merge queue; brief lanes "branch + heads, no PR". A bad change in a batch gets dropped from the batch, not fixed in place while the batch waits. Related: [[reserved-schema-numbers-go-stale-with-parallel-lanes]], [[local-verify-then-admin-merge]].

- 4 Nov 2026 (build round 2, decisions 343-344), Ruben:
  - New and changed code follows SIG 5-star: at most 15 lines per unit, complexity at most 5, at most 2 parameters, no repeated 6-line blocks. Gate 122 compares each PR with development, and the PR body gives before and after numbers.
  - One build lane per app checks only touched files while building, then runs the full suite once on a branch combining all of that app's PRs.
  - The coordinator may merge the nextcloud-vue library batch.
  - Pixel-perfect matching to the boards is left to a later agent.
