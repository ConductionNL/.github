---
name: git-add--a-committed-the-workspace-superrepo
description: "The shell cwd resets to apps-extra between commands, so git add -A staged 3759 workspace files including the VNG client repo"
metadata:
  node_type: memory
  type: reference
  originSessionId: c87985f6-fc3c-4c6e-a61f-2104225cda68
  modified: 2026-08-31T16:13:24.628Z
  hub: hub_git-safety
  visibility: public
---

`git add -A && git commit` intended for **pipelinq** ran in the **apps-extra
superrepo** and committed **3,759 files / 945,778 insertions**, including
`Softwarecatalogus` and `SovereignWorkplace` — the VNG client repo that
CLAUDE.md says must NEVER be committed.

🔑 **The cause is not forgetting to `cd`. It is that the cwd RESETS.** Several
tool calls in this environment end with *"Shell cwd was reset to
…/apps-extra"* — running `gh` from `$HOME`, and background commands, both do
it. A `cd` from three calls ago has silently expired, and `git add -A` then
acts on whatever repo the shell is standing in.

## The tells, in the command's own output

- `warning: adding embedded git repository: <name>` repeated for every scratch
  clone in apps-extra. One of these is enough to stop.
- A file count wildly larger than the change: `3759 files changed` for work
  that touched 217.

## Do this instead

Verify the repo **in the same command that stages**, never earlier:

```bash
cd /path/to/app && git rev-parse --show-toplevel && git add -A && git commit ...
```

and read the `N files changed` line against what you expect before pushing.

⚠️ Recovery, when it is not yet pushed: `git reset --mixed HEAD~1` restores the
superrepo's prior working state exactly (it had 262 pre-existing modified
entries; all survived). Confirm with `git diff --cached --name-only | grep -ci
softwarecatalogus` returning 0.

Related: [[git-commit-takes-the-whole-index-not-your-paths]] — `git add <file>` then `git commit` commits the WHOLE
index, the same failure from the other direction. [[hub_git-safety]].

## The cwd also LEAKS from parent to subagent (2026-09-12)

New form, and more dangerous than the reset. I `cd`ed into `~/memcap-work/ratchet-dossiq` to verify something. A **running subagent that owns a different clone** then reported its own working directory as `ratchet-dossiq`, a checkout it had been explicitly told to stay out of.

🔑 **A parent session's `cd` is visible to subagents.** Combine that with [[two-agents-in-one-checkout-corrupt-each-others-runs]] (a branch switch mid-gate made a diff read EMPTY and pass) and the parent can silently aim an agent's relative-path commands at somebody else's checkout, where the failure looks exactly like a passing run.

**Two rules that close it:**
1. **Agents must pin absolute paths** into their own clone and never rely on the shell cwd. The one that caught this printed `git rev-parse --show-toplevel` inside the run to prove where it actually executed, which is the check that makes the claim verifiable rather than assumed.
2. **The parent returns to a neutral cwd** immediately after borrowing any clone, and prefers `git -C <dir>` over `cd` so the cwd never moves at all.

Related, same day and same shape: a relative-filename **Playwright screenshot writes into the root of the live `apps-extra` checkout**, not into the agent's corpus; 77 strays from earlier sessions were sitting there. An absolute path is refused because the only writable roots are `apps-extra` and its `.playwright-mcp` subdirectory, so write into your own directory under the repo and verify nothing was left behind.
