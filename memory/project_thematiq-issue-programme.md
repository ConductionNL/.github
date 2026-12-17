---
name: thematiq-issue-programme
description: 2 Oct 2026 programme to solve every open ConductionNL/thematiq issue with 8 parallel lanes; coordinator merges
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
Started 2 Oct 2026. Ruben: solve ALL open thematiq issues and clear all debt; coordinator may --admin merge into development on local green; occ commands move nldesign:* -> thematiq:* with no aliases (old-name compatibility left to the import/export feature); as many parallel lanes as needed.

**Why:** thematiq had 59 open issues (bugs, feature trackers, stale debt); the build-all lane 4 had stalled on feat/token-value-types.
**How to apply:** ledger + brief in `~/memcap-work/issues-thematiq/{STATE.md,brief.md}`; each lane resumes from `<lane>/STATE.md`. Lanes prepare, coordinator merges in series with the suite between merges ([[landing-squash-prs-in-series-needs-the-test-suite-between-merges]]).

**Outcome (3 Oct 2026):** every open issue closed except #894, which tracks the owed browser checks (Ruben chose: close trackers, track checks in one issue). ~75 PRs landed by the coordinator through `coord/batch.sh` / `merge.sh` (full PHPUnit + vitest on the combined tree, pinned to the tested head). Left for Ruben: PR #781 (stale @spec paths; the classifier refused accepting #889's deletions on its branch). Lessons: `Closes #N` never auto-closes on `development` (not the default branch); the coordinator's own TMPDIR grew to 5.8 GB and nearly filled the disk ([[eight-lanes-on-one-repo-rebooted-wsl]]).

**Final (4 Oct 2026):** zero open issues. #894's live checks ran on a disposable NC 35.0.1 (`nextcloud:35-apache`, sqlite, app copied in with `docker cp`, appstore off, port 8097) and found 14 bugs (#931-#944); a second and third run confirmed the fixes and found #952 #953 #968 #969 #970 #975, all fixed and landed. #781 resolved with Ruben's approval; #860 had been merged by another session. Lesson: live runs on a real instance find what unit/vitest gates cannot (cascade order vs inline styles, NC 35 dialog focus, CSS-module toast classes, relative-colour alpha) — budget one per feature wave.

**Closing state (4 Oct 2026, evening):** zero open issues and zero open PRs. The nightly token sync was rebuilt (it now converts upstream themes and gates them on the token-set tests, never touches hand-authored sets, keeps local overrides/pins). Release PRs merged once per Ruben, with a sync-back (#1002) to clear the beta version-line conflict. Ruben's standing choices: occ rename stays a minor release; repaired dark-mode colours accepted; nijmegen/pzh/tilburg/dinkelland/tubbergen primaries pinned.
