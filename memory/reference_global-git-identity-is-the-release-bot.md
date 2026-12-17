---
name: global-git-identity-is-the-release-bot
description: "~/.gitconfig names \"Conduction Release Bot\" (since 2026-08-27), so every fresh clone outside the workspace commits as the bot; set a repo-local identity in every clone"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-11T04:39:11.909Z
  hub: hub_git-safety
  visibility: public
---

`~/.gitconfig` sets `user.name = Conduction Release Bot`, `user.email = release-bot@conduction.nl`. The file was last written **2026-08-27**. The workspace superrepo hides this: `apps-extra/.git/config` overrides it locally with **Ruben van der Linde \<ruben@conduction.nl\>**, so the session banner shows Ruben and nothing looks wrong.

**Every fresh clone in `~/memcap-work` inherits the bot.** Branch commits are authored by the bot; a GitHub squash merge then makes Ruben the author but appends `Co-authored-by: Conduction Release Bot`. Found 2026-09-11 by two subagents independently (decidiq #1273, #1274). 23 decidiq commits on `development` since 08-27 carry the bot, some of them legitimate release bumps.

**Why it may be deliberate:** release-bump automation commits as the bot, so a session may have set it globally for that. Do not flip the global config without asking Ruben.

**How to apply:** in every clone, before the first commit:
`git config user.name "Ruben van der Linde"; git config user.email ruben@conduction.nl`.
Put that line verbatim in every subagent brief that may commit. Check with `git log -1 --format='%an <%ae>'` after the first commit.

Related: [[claude-md-beats-the-harness-attribution-instruction]] · [[hub_git-safety]]

**RESOLVED 2026-09-11 by Ruben's decision:** global reset to Ruben van der Linde \<ruben@conduction.nl\>. The bot config is backed up at `~/.gitconfig.bak-2026-09-11-releasebot`. Release automation that needs the bot identity must set it per repo or per command (`git -c user.name=... commit`), never globally. If `git config --global user.name` ever reads the bot again, some session re-set it: report it rather than silently flipping it. Keep setting the identity per clone in agent briefs anyway; it costs nothing.

## It leaks onto `development` through the SQUASH, even when you merge as Ruben (2026-09-11)

Five squash merges today (nc-vue #1082, launchpad #605/#606/#607, dossiq
#2373) landed authored by Ruben, but each carries a trailer GitHub wrote
itself: `Co-authored-by: Conduction Release Bot <release-bot@conduction.nl>`.
The branch commits had been made under the bot identity, and GitHub's DEFAULT
squash message credits every distinct branch author. Nobody typed that trailer,
so no grep of our own commit messages finds it before the merge.

🔑 Check before merging: `git log --format='%an' origin/development..<branch> | sort | uniq -c`.
If any author is the bot, merge with an EXPLICIT message, which GitHub uses
verbatim: `gh api -X PUT repos/ConductionNL/<repo>/pulls/<n>/merge -f merge_method=squash -f commit_title="..." -f commit_message="..."`.
Rewriting the branch is not available (the hook blocks force-push), and the
merged five stay as they are rather than rewrite `development`.
