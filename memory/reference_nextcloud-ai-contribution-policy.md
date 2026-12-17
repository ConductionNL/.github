---
name: nextcloud-ai-contribution-policy
description: Nextcloud has an org-wide AI Contribution Policy with hard rules for agent-made PRs; read it before any contribution to a nextcloud/* repo
metadata:
  node_type: memory
  type: reference
  originSessionId: 2de96f13-c99e-4aeb-a254-c4defcf4624e
  modified: 2026-09-22T16:13:01.578Z
  hub: working-style
  visibility: public
---

Nextcloud enforces an org-wide AI policy. It lives in the **`nextcloud/.github`** repo, NOT in the app repos, so looking for `AGENTS.md` in `nextcloud/assistant` finds nothing and proves nothing. That mistake cost a non-compliant PR on 2026-09-22.

**Sources (all in https://github.com/nextcloud/.github):**
- `AI_POLICY.md` — the AI rules
- `AGENT_MD_SNIPPETS.md` — the same rules phrased as agent instructions, with must/never lists
- `CONTRIBUTING.md` — DCO, unit tests, license headers, conventional commits
- `.github/pull_request_template.md` — the org PR template, one AI disclosure checkbox

**Hard rules that bite an agent:**

| Rule | Consequence |
|---|---|
| Every AI-assisted commit needs an `Assisted-by: AGENT_NAME:MODEL_VERSION` trailer (e.g. `Assisted-by: ClaudeCode:claude-opus-5`) | missing = undisclosed AI use, PR may be closed |
| Every commit needs `Signed-off-by:` (DCO) | a **DCO** check runs on the PR and fails without it |
| 🔴 **The agent must NEVER add `Signed-off-by`** | only a human can legally certify the DCO; the human runs `git rebase --signoff` |
| 🔴 **The agent must NEVER write issue bodies, PR descriptions or review comments** | must be in the contributor's own words; grammar/translation help is the only exception |
| 🔴 **The agent must NEVER open issues or PRs autonomously** | every contribution composed, reviewed and submitted by a human → [[show-upstream-issue-and-pr-text-before-posting]] |
| PR description must disclose HOW AI was used | the ticked checkbox alone is thin |
| Changed and added code must be unit tested | no exemption for AI-generated code |
| New features must be tested on a live instance **by the contributor** | "providing test instructions for an AI agent to execute is not a substitute" |
| Comments document the code, never the process | no "changed X to Y", "as requested", "this fixes ..." |
| One PR, one concern; no incidental refactors | scope drift reads as unreviewed AI output |

The agent is also required to **warn the contributor when an action would violate the policy**, before taking it.

🔑 Check `gh pr checks <n>` after opening: **DCO** is a real check that fails silently to anyone who does not look.
