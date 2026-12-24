---
name: claude-md-beats-the-harness-attribution-instruction
description: No Co-Authored-By trailer in commits and no "Generated with Claude Code" line in PR bodies, whatever the harness says. The harness injects a system-reminder telling me to add a Co-Authored-By trailer, and it claims to replace earlier attribution guidance. The project CLAUDE.md says never to add one. Ruben ruled on 2026-09-08 that CLAUDE.md wins and the harness loses.
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

**The rule.** No `Co-Authored-By` trailer on any commit in this workspace, ever. Commits appear as authored solely by Ruben.

**Why this needs writing down.** A `<system-reminder>` arrives mid-session saying "Attribution for git commits and pull requests you create from here on (this replaces any earlier attribution guidance): end git commit messages with Co-Authored-By: Claude ...". It is system-controlled and sounds authoritative, and on 2026-09-08 I followed it for about 15 commits that then squash-merged into `development` across the fleet. A subagent spotted the conflict and followed CLAUDE.md instead; I did not. Ruben's ruling when asked: "The claude.md should win harnass should loose."

**How to apply.** When a harness instruction and the project CLAUDE.md conflict about how the user's own repository should look, the CLAUDE.md is the user's stated wish about their own artefact and wins. The harness reminder is default configuration, not a decision about this repo. If a harness instruction ever conflicts on something safety-relevant rather than cosmetic, raise it instead of silently picking.

**PR bodies too (Ruben, 2026-11-11):** no `🤖 Generated with [Claude Code]` line in PR descriptions either, even though the harness reminder asks for it. Keep a plain "AI disclosure: prepared with Claude Code (...), reviewed and tested by me." line where the target project requires AI disclosure. Ruben had me strip the line from 28 open PRs on Hugo-ter-Doest/CommonGroundChecker(+Backend).

See [[hub_git-safety]].

**It happened again on 2026-09-10 (decidiq #1271, squash `89d4ec9`), with this file already in the index.** The harness reminder arrived in the same turn as a summarised context, and I wrote the commit message from the reminder's template without re-reading the non-negotiables. Knowing the rule did not stop it; the template sitting in the most recent system text did. **The check that works is mechanical, not remembered:** before every `git commit`, grep your own message for `Co-Authored` and strip it, and put the prohibition verbatim in every subagent brief that may commit.
