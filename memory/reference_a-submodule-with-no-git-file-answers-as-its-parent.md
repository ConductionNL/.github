---
name: a-submodule-with-no-git-file-answers-as-its-parent
description: opencatalogi lost its .git pointer file, so every git command run there silently reported the SUPERPROJECT's remote, branch and 5,642 dirty files — and 67 tracked files were missing with nothing to notice.
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

Found 2026-08-27 because a wrong-looking remote was questioned.

🔴🔥**A SUBMODULE DIRECTORY WITH NO `.git` FILE IS NOT A REPO — AND GIT DOES NOT
SAY SO.** `git -C opencatalogi remote get-url origin` returned the
**apps-extra superproject's** remote; `status` returned the superproject's
5,642 dirty files; `log` showed the superproject's commits. Every command
"worked". The tell was a remote that made no sense for that app.

🔑 **The diagnosis is one command:** `ls -d <dir>/.git`. Absent ⇒ git walked UP.
Compare `git -C <dir> rev-parse --show-toplevel` against the dir itself — if it
names the parent, nothing you run there means what you think.

🔑 **The history is usually fine.** `.git/modules/<name>/` survived intact with
the correct remote, `worktree` path and full branch config. Repair is one line:
`printf 'gitdir: ../.git/modules/<name>\n' > <dir>/.git`.

⚠️**It came back THREE TIMES in one session** (10:41, 12:03, 14:49) (and with it, 67 tracked top-level
files — `.gitignore`, `LICENSE`, `CLAUDE.md`, `phpstan.neon` — vanished from
disk while an old snapshot of them appeared under `opencatalogi/opencatalogi/`,
www-data-owned, timestamped minutes earlier). ~40 session dirs existed under
`/tmp/claude-1000/…`; another session had an `opencatalogi-demo` compose stack
up. **Do not race a parallel session for a directory** — restore the `.git`
pointer (protective: it stops git silently hitting the superproject) and hand
the rest to the user.

🔑**`git diff A B` on a stale branch reads as MASS DELETION.** The same
directory showed `-4,509 lines` against development; `git diff A...B` (three
dots) showed the real 2-file change. Two-dot diff counts the base's newer work
as your deletions. **GitHub's merge uses the merge base, so the merge itself is
safe** — only the two-dot *reading* is wrong.

🔑**Deleted-file recovery, safely:** confirm the copy is redundant before
removing it — hash each file and look for the blob anywhere in history
(`git rev-list --all -- <path>` + `git rev-parse <c>:<path>`). All 11 differing
files were found in history, so the 304M copy was provably an old snapshot.
Restore only the deletions (`git restore --source=HEAD -- <deleted paths>`),
never a blanket `checkout -- .`, which would revert real in-progress edits.

🔑 **What the nested copy IS matters for diagnosis.** It held an OLDER,
PUBLISHED version of the app (86-line `info.xml` where development has 198, a
`.forgejo/` dir that no longer exists). That is the shape of an app-store
tarball, whose root entry is `<appid>/`, being extracted INTO the app's own
directory instead of into `custom_apps/`. Owner was `www-data`, and only the
main `nextcloud` container maps that path, so the writer is inside it. Not yet
attributed: no Installer activity appears in `nextcloud.log`.

🔑 **A recurring corruption silently invalidates measurements taken during it.**
Several `git ls-tree origin/development` reads returned apps-extra's tree (0
files under `src/`, a workspace commit message) before I noticed. When a repo
may be corrupted, measure from a fresh `git clone --depth 1` or the GitHub API,
never from the suspect checkout.

See [[check-for-a-parallel-fix-before-building-one]] and
[[submodule-worktree-and-snap-gh-traps]].
