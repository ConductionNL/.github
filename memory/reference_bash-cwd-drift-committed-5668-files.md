---
name: bash-cwd-drift-committed-5668-files
description: "Bash cwd persists between calls and drifts silently; a git add -A on the drifted path committed 5,668 files to another workstream's branch. Always use git -C."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-15T22:57:11.981Z
  hub: hub_git-safety
  visibility: public
---

🔴🔥🔥🔥 **THE PERSISTENT BASH CWD IS NOT A CONVENIENCE, IT IS A LOADED GUN.**

`git add -A && git commit` run after the shell had drifted committed **5,668 files
/ 326,855 insertions / 1,765,308 deletions** into the `apps-extra` PARENT repo, on
another workstream's branch (`fix/record-cycle-and-schema-version`), sweeping in
submodule pointer moves and mass deletions. It was never pushed; `git reset
--mixed HEAD~1` restored the exact session-start HEAD with the working tree
untouched, and the reflog confirmed it.

**The rule: every git invocation uses `git -C <absolute-path>`.** Not `cd` then
git. Not "I was just in that directory". The cwd survives across tool calls and a
`cd` in one call silently changes the next.

⚠️ **This drifts SILENTLY and the read-only symptoms look like real findings.**
The same drift in this session also produced:
- "`lib/Mcp/HermiqToolProvider.php` doesn't exist on development" — completely
  wrong, I was in the scratchpad;
- a `CHANGELOG.md` read that returned hermiq's file while I believed I was in
  docudesk;
- `git rev-parse HEAD` returning the parent repo's SHA while reasoning about a
  submodule's branch.

Four occurrences in one session; only the fourth was destructive. The read-only
ones are more dangerous per-occurrence, because a wrong answer delivered
confidently gets built on.

🔑 **Corollary — `git add -A` is never safe when you are not certain of the repo.**
Stage named paths (`git -C <path> add <file>`) so a drifted cwd cannot turn a
one-file commit into a repo-wide one.

Related: [[shared-checkout-branch-switched-under-me]] — the same session
had the shared checkout switched to another workstream's branch mid-run, which is
the other half of "verify WHERE you are before trusting any git result".
