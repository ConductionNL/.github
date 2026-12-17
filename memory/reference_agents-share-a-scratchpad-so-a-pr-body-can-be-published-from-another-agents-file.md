---
name: agents-share-a-scratchpad-so-a-pr-body-can-be-published-from-another-agents-file
description: "an agent's scratchpad pr.md was overwritten by a different change's PR description and nearly published onto the wrong PR; author and publish in one command instead"
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  visibility: public
---

🔴🔥**A SCRATCHPAD `pr.md` IS NOT PRIVATE TO ONE AGENT.** On 2026-09-09 an
agent's `pr.md` was overwritten with **another change's PR description** inside
what looked like its own session directory. A python edit then failed, leaving
`gh pr edit` about to publish that foreign text onto an unrelated PR. It was
caught only because the agent re-read what it was about to publish.

🔑 **The failure mode is an agent publishing someone else's description and not
looking.** Nothing errors. The file exists, it is well formed markdown, and the
`gh` call succeeds.

## The fix is structural, not a habit

**Author and publish in ONE command**, so there is no window between writing the
body and sending it:

```
gh pr create --body-file - <<'EOF'
...
EOF
```

⚠️ Do not write `pr.md`, then run a separate edit, then publish. Every gap
between those three steps is a window where another writer lands.

🔑 Note this compounds a known constraint: `gh` is a snap and **cannot read the
scratchpad at all** → [[gh-is-a-snap-and-cannot-read-the-scratchpad]],
so bodies already have to arrive on stdin. Piping the heredoc directly closes
both problems with one change.

⚠️ Same class as
[[two-agents-in-one-checkout-corrupt-each-others-runs]]: shared
mutable state between agents, corrupting silently rather than erroring. A clone
belongs to one agent until its final message, and so does a file it intends to
publish from.
