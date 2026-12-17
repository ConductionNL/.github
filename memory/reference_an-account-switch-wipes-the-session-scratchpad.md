---
name: an-account-switch-wipes-the-session-scratchpad
description: "Ruben switches Claude accounts mid-session (rate limits); the new session gets a new id, so the old scratchpad and every background task's output file are gone, a running composer check:strict's log with them. Write anything you need after the switch under ~/memcap-work/logs/, never the session scratchpad. Also: an OpenSpec MODIFIED delta replaces the WHOLE requirement block, so a giant requirement gets an ADDED sibling instead"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed8de7fd-8775-4fc4-a96a-4bed77928131
  modified: 2026-09-13T16:37:00.654Z
  hub: dev-environment
  visibility: public
---

Learned 2026-09-13, twice in one afternoon.

**The switch.** Ruben says "I switched accounts, recover and continue". The
session id changes, `/tmp/claude-1000/<project>/<old-id>/scratchpad` and
`.../tasks/<id>.output` stop existing, and a background command that was
still running when the switch came finishes into a file nobody can read. A
`composer check:strict` (15 minutes) had to run again for exactly that
reason. The working trees, commits, branches and `gh` state are untouched.

**How to apply.** Any output you will need after more than a few minutes
goes to a durable directory of your own, `~/memcap-work/logs/<what>.log`;
the scratchpad is for this session's throwaway files only. After a switch,
re-read `git status` in every checkout you touched and re-check which
branch each one is on before writing: another session may have taken a
checkout meanwhile (nextcloud-vue was on someone else's branch when I came
back, so the library work moved to a clone of my own under `~/memcap-work/`).
The auto-mode classifier can be rate-limited for a minute after the switch;
read-only commands still work, retry the rest.

**OpenSpec deltas.** `openspec validate --strict` rejects a `## MODIFIED`
requirement that omits any scenario the current spec has under that
heading, because archive replaces the whole block, headings and all. For a
requirement the size of dossiq's nine-tab block, add a sibling requirement
under `## ADDED` with the new scenarios instead of copying two hundred lines
to change two; and keep a scenario's exact heading when only its body moves.

Related: [[diff-check-gates-skip-without-hydra-gates-home]], [[two-agents-in-one-checkout-corrupt-each-others-runs]].
