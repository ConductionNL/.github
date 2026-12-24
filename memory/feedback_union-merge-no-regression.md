---
name: union-merge-no-regression
description: "When syncing local development with Codeberg origin/development, UNION both sides — preserve all origin work AND all local work. No regression of features, tests, or gates."
metadata:
  node_type: memory
  type: feedback
  originSessionId: c0de378c-c133-476c-a2d7-7c3f8e7000f4
  hub: working-style
  visibility: public
---

When pulling/merging Codeberg's `origin/development` into local `development` (e.g., shillinq, launchpad, pipelinq), the goal is to RECONCILE both sides — keep everything from origin AND everything from local. Never sacrifice one for the other.

**Why:** User said this 2026-06-08 after I launched a launchpad sync agent that risked losing 263 origin commits of parallel-session work, AND after spec-build agents repeatedly noted "1 origin commit divergence" as if it could be deferred. The expected behavior: both sides are real work that needs to be preserved in the merged history.

**How to apply:**
- Default conflict-resolution strategy: **union**, not pick-one-side. If both sides edited the same file, integrate both sets of changes.
- For tabular content (l10n JSON, registry entries, manifest pages): union keys; if a key appears on both with different values, prefer origin's only when origin is the explicit owner of that field (e.g., display-name renames, locale corrections).
- For PHP services with new methods: append both sets of new methods (HEAD's additions + origin's additions), dedupe by signature.
- For schemas/registers: union fields; if a field exists on both with diverging types, escalate to the user — both can't be right.
- Hard guardrails — items that must NEVER be lost in a sync:
  - **App Store IDs in appinfo/info.xml** (e.g., launchpad keeps `<id>mydash</id>` even though display is LaunchPad; see [[launchpad-app-id]])
  - **Namespace declarations** (e.g., `OCA\LaunchPad`)
  - **All schemas/methods we built locally** — running `composer dump-autoload` after the merge and `php -l` on every touched .php file must succeed
  - **All schemas/methods origin built** — running tests against origin's contract must pass
- Run hydra-gates BEFORE the merge (record baseline) and AFTER (must match or improve). Regression = block the commit.
- Run PHPUnit full suite BEFORE and AFTER. New failures = block the commit.
- Verification step before `git commit`:
  - `grep -rn '^<<<<<<< \|^=======$\|^>>>>>>> '` returns nothing
  - Smoke-test key methods from both sides via `php -r` or focused PHPUnit filter
  - Compare gate count delta vs pre-merge baseline

**Trade-off:** Union merges grow files. That's fine. The alternative — losing one side's work — is worse.

Related: [[always-fix-preexisting]] — when the merge surfaces pre-existing problems (latent bugs in either side), fix them in-batch on the merge commit, don't defer.
