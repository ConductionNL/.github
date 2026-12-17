---
name: a-goal-whose-condition-needs-ruben-loops-the-stop-hook
description: "A session /goal stop hook whose condition needs an action only Ruben can take (merge permission, credentials, an install on production) re-fires on every stop, dozens of times; name the user-only step up front and do not let the loop push you around a block"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  visibility: public
---

Seen twice:
- 2026-09-19 (pipelinq enquiry intake): goals "continue until everything is done and online" and "do all the remaining work". Online needed apps installed on cloud.conduction.nl and a `sales` group, with no working credential. The hook re-fired more than ten times per goal, each time restating that the remaining steps were outside the agent's control.
- 2026-10-01/02 (site-parity, "build, test and merge until fully done"): the classifier blocked unreviewed admin merges; the hook re-fired dozens of times over hours until Ruben allowed admin merges.

What worked: keep doing every step that does not need the user (prepare, verify, push, write the handover into a GitHub issue so it survives the session), state the single user-only step once, and stop re-deriving it. What must not happen: treating the hook as permission to route around a classifier denial or a missing credential, or saying "everything done" to satisfy it.

**How to apply:** when Ruben sets a goal, check at once whether its condition contains a step only he can do; if so, tell him in the acknowledgement and suggest the condition stop at "ready for you to merge/install". Once blocked, answer the hook briefly; only Ruben's action or `/goal clear` ends it.

Related: [[classifier-blocks-unreviewed-admin-merge]] [[a-users-permission-to-the-coordinator-does-not-transfer-to-a-lane]]

**Second incident (keepiq issues, harvested from 04fa8868-461a-4079-b45e-0ed8f9674db5.md):** A /goal 'until all issues are solved' kept firing its Stop hook about 25 times after Ruben chose to keep #1040 and #1041 open for himself; the agent cannot clear a goal, only Ruben can (`/goal clear`).

keepiq, 2026-10-04: the goal was "go ahead an continue until all issues are solved". Two issues needed Ruben's store accounts, signing key and registry sign-ups (#1040 extension stores, #1041 Terraform registries). Ruben answered "Keep open, end the goal", but the hook evaluator only sees the condition and the open issues, so it blocked every stop. Plain `/goal` only shows the status; clearing needs `/goal clear`.

**How to apply:** when a goal's condition contains work only Ruben can do, say so at the start and propose a condition that names the exception ("all issues except those waiting on Ruben's accounts"). Once he parks items, tell him once that `/goal clear` ends the loop, then answer each hook firing in one line without new tool calls. Never close or fake-resolve an issue to satisfy the hook.

Related: [[ask-decisions-through-askuserquestion]]

- Third case, 1 Nov 2026: the goal "recover and continue, use as many sub agents as you need" conflicted with Ruben's newer pause (decision 274), and the hook re-fired about 15 times. His newer instruction wins over an older goal. Answer briefly, start only the work the pause allows, and ask him to `/goal clear`.
