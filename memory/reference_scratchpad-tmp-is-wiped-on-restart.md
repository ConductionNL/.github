---
name: scratchpad-tmp-is-wiped-on-restart
description: The session scratchpad under /tmp does not survive a Claude Code process restart — uncommitted agent work in it is lost outright
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

# /tmp scratchpad clones do not survive a restart

Cost 2026-08-22, twice in one session, during the fleet app-id rename.

**What happened.** Long-running rename agents worked in clones under the session scratchpad (`/tmp/claude-1000/<project>/<session>/scratchpad/…`). The Claude Code process exited and restarted mid-programme. The scratchpad was gone with it, taking **~1,525 files of finished-but-uncommitted dossiq rename work** and a 99-conflict humaniq merge resolution. Both had to be redone from scratch.

**Why it is easy to miss.** Everything else survives a restart: agent transcripts persist on disk, pushed branches and PRs are safe, and the notification even says "their transcripts are saved on disk, so their progress is not lost" — which is true of the *reasoning* and false of the *working tree*. An agent that finished successfully can still leave nothing behind.

🔑 **Work that only exists in the working tree is work that only exists until the next restart.** The scratchpad is for throwaway output, not for a clone someone is editing for an hour.

**What to do instead**
- Clone into a durable path for anything an agent will edit over a long run — e.g. `/home/<user>/<programme-name>/` (add it to `additionalDirectories` if needed). `/tmp` is fine for logs and one-shot output.
- Commit early on a feature branch and push, even mid-work: a pushed branch is the only reliable checkpoint. `git stash` does not help — it lives in the same doomed `.git`.
- After ANY restart, re-derive state from the REMOTE (`gh pr list`, `git ls-remote`) before assuming an agent's work landed. A branch that does not exist on the remote never happened.

**Again 2026-10-26.** A design agent's finished LpVandaag board (never pushed) and two thematiq clones vanished with the scratchpad between sessions. Worse, the next command was `cd <gone-clone> && git status; git fetch; git checkout -B <branch>`: the `cd` failed, and everything after the `;` ran in the cwd, the checkout MOUNTED into :8080. It only stayed harmless because the new branch was the same commit. 🔑 Briefs now say: clones under `/home/rubenlinde/fix-clones/`, push as soon as it renders, and chain every command after a `cd` with `&&`, never `;`.

Related: [[a-quiet-push-with-no-upstream-does-nothing]] (a commit line is not proof of a push) · [[check-for-in-flight-work-in-every-repo-including-your-own]].
