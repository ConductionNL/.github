---
name: concurrent-goal-sessions-share-one-instance
description: Multiple parallel /goal sessions contend on the ONE shared nextcloud instance — dual occ upgrade hangs it
metadata:
  node_type: memory
  type: reference
  originSessionId: 63c33112-23c5-4da4-a895-f19b705fda55
  modified: 2026-08-16T18:29:40.540Z
  hub: dev-environment
  visibility: public
---

Overnight fleet-wide `/goal` runs are sometimes launched as MULTIPLE concurrent Claude sessions (evidence: sibling worktrees like `/home/rubenlinde/scholiq-goal2/*` and `/home/rubenlinde/gate19-worktrees/*` appear mid-run; branches you surveyed vanish/rename under you; a repo's `development` fast-forwards to work you didn't do — e.g. hermiq's cli-runner-governed-mcp feature landed by another session while I worked).

**They all share the ONE dev nextcloud container (`nextcloud`, localhost:8080).** This bites hardest at the "bring env in line + run e2e" step:
- Two sessions each ran `php occ upgrade` at the same time → BOTH spun at 90% CPU with ZERO db/log/stdout progress for 25+min, instance stuck in `maintenance:true` / 503-for-everyone. The hung upgrade wrote 0 bytes (stuck in app bootstrap before printing). A concurrent session's HeadlessChrome was hammering 503s trying to e2e.
- Fix that worked: `kill` both `php occ upgrade` procs (no DB migration was in-flight — `pg_stat_activity` showed no oc_ queries, so killing was safe) → `occ maintenance:mode --off` → single `occ upgrade` → "No upgrade required" + `maintenance:false,needsDbUpgrade:false`. Instance healthy.
- After an upgrade cycle, deps get DISABLED: pipelinq needed `occ app:enable deck timemanager` (both installed-but-disabled) before its UI rendered instead of "Required apps are missing".
- First app-page hit after upgrade returns `000`/curl-timeout (cold opcache/app boot); retry with `-m 45` → 200.

## They also work the SAME BACKLOG — check before starting, and merge for the union (2026-08-16)

I spent a session on shillinq's failing e2e specs. Mid-flight, another session
merged **#867** ("repair the 21 failing Playwright tests"), then **#872**, over
the same files. My PR went `CONFLICTING`, and **`--admin` does NOT override a
conflict.**

🔑🔥🔥 **INDEPENDENT SESSIONS CONVERGE ON THE SAME DIAGNOSIS.** We separately
found the `rowRoute` dead-rows bug, the ApexCharts-draws-SVG-not-`<canvas>`
selector, and the fictional `bbv-dashboard-year` control. Convergence is a
*correctness signal* — but it means duplicated spend, and duplicate ISSUES: my
#864/#868 duplicated their launcher fix and their #865. **Before filing, search
open issues; before starting a sweep, `git log origin/development` for it.**

🔑🔥🔥 **RESOLVE FOR THE UNION, NOT FOR YOUR SIDE.** Taking "mine" wholesale would
have lost real work, and so would taking "theirs":
- theirs was **stronger** three times — tolerating an honest empty state on a
  bare CI instance where mine demanded a painted SVG (mine would have gone red
  in CI while passing on my seeded rig), and asserting a re-query at the
  network level via `waitForResponse`;
- mine held coverage theirs **dropped** — their rewrite turned the REQ-BBVW-007
  audit-trail test into a 404-path test. Both were worth having, so **both were
  kept**, not one chosen.

🔑🔥🔥🔥 **THEIR RED TEST + MY ROOT CAUSE = THE FIX.** They rewrote the fiscal-year
test, watched it surface a null `scope.fiscalYear`, filed **#869** and left it
RED rather than relaxing it. I had independently found the cause
(`filters.id` matching nothing → [[a-filter-on-a-non-property-matches-nothing]]).
Their unrelaxed test is what made the bug *findable*, and my fix turned their
test green with **zero edits to it**. 🔑 **A red test someone refused to soften
is an asset — merge onto it, don't replace it.**

⚠️ **Merge at PARITY, measured against the base's CURRENT run** — development had
moved twice while I worked, so the baseline I measured first was already stale.
Final: 15 failing on each, identical job sets, zero regressions.

**Working posture under contention:** do the git consolidation + isolated per-app unit tests (safe, no shared state) freely; treat the shared instance as a contended resource. Don't blindly re-run occ upgrade if one is already running. Verify the instance is actually yours-to-fix before killing procs, but a demonstrably-hung dual upgrade (CPU-spin + zero DB/log progress) IS safe to clear. See [[no-deploy-to-shared-dev-instance]] and [[apphost-bootstrap-load-order-kills-listeners]] (bootstrap-loop is a plausible hang cause).
