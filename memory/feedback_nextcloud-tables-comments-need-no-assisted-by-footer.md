---
name: nextcloud-tables-comments-need-no-assisted-by-footer
description: "Comments, replies and PR descriptions posted for Ruben on nextcloud/tables carry no \"Assisted by\" footer, although AGENTS.md (23 Nov 2026) asks for one; Andy agreed."
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-11-23T20:42:02.805Z
  visibility: public
---

nextcloud/tables' AGENTS.md (updated 23 Nov 2026, #3319) asks that every AI-drafted issue or comment ends
with a footer such as `Assisted by AGENT_NAME:MODEL_VERSION`. Ruben checked with Andy Scherzinger and decided
on 23 Nov 2026: replies and comments posted for him on nextcloud/tables go out WITHOUT that footer.

**Why:** Ruben reviews and approves every reply before it is posted; Andy (who wrote the policy update) is
fine with that.

**How to apply:** don't add the footer to review replies, PR comments or PR descriptions there. PR
descriptions still tick the repository template's "generated using AI" checkbox, and commits keep the
`Assisted-by:` trailer (that is a separate rule). Related: [[a-review-check-by-new-comments-misses-unanswered-threads]].
