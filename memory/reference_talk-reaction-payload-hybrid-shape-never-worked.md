---
name: talk-reaction-payload-hybrid-shape-never-worked
description: "hermiq Talk approval reactions were 100% inert — the payload was read from two different spreed shapes at once, and the unit fixture encoded the same hybrid so the bugs cancelled out"
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-30T08:20:56.648Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

2026-07-30, hermiq PR #75. Live-verifying `talk-approval-reactions` §5 found the whole
reaction feature had **never worked once**, with a green unit suite.

**🔑🔥 A mock that accepts a payload the producer never sends certifies a path that cannot run.**
spreed puts the reacted-to note and the emoji at *different depths per invocation type*:

| type | message id | emoji |
|---|---|---|
| `Like` | `object.id` | `content` (top level) |
| `Undo` | `object.object.id` | `object.content` |

`readDecision()` took `content` from the top **and** the id from `object.object` — one field
from each shape, matching NEITHER. A 👍 had no message id; an un-react had no emoji; both
returned null *before* the authorization check. The test fixture built the same hybrid, so the
two bugs cancelled and the suite stayed green. The prior task-status note even asserted the
contract as "id in `object.object.id` and emoji in `content`" — that reads as one shape but is
two, and nobody caught it because it was only ever compared against the matching mock.
Mirror the producer (`BotService::afterReactionAdded`/`afterReactionRemoved`) exactly.

**🔑🔥 A read-after-write of an object created in the same request can miss — and returning
false from a branch that logs nothing makes it invisible.** `TalkApprovalBinding::bind()`
re-fetched the approval it had *just been handed* by uuid. From inside the creating request the
find missed, the method returned false silently, and the request was posted to Talk with no
record of which message carried it — so every reaction on it resolved to no approval. It looked
intermittent: run 1 bound fine, run 2 posted its message and stored neither room nor message id.
Fix = take the `ObjectEntity` the caller already holds (no read that can fail) and log loudly on
incomplete input. See [[or-saveobject-put-semantic-nulls-omitted]].

**🔑 Prove a negative test isn't green-but-dead.** 5.3 (non-reviewer's 👍 must not decide)
"passed" while the listener was entirely inert. Only raising the loglevel and *seeing*
`Reaction from a non-reviewer ignored` proved the reaction reached the guard rather than never
being delivered. A security assertion that passes because nothing ran is worthless — confirm the
code path executed. Related: [[api-green-is-not-ui-green]].

**⚠️ Diagnosis gotchas hit on the way:**
- `tail -500 nextcloud.log` on this instance covers ~1 second. `grep` the whole file.
- At debug level NC logs `dirty table reads` exceptions from its own DB layer — noise, not a bug.
- Before believing "the event never fires", check the bot's features (`occ talk:bot:list`) —
  reactions need `FEATURE_REACTION` (bitmask 8) *and* `FEATURE_EVENT` (4) for in-process dispatch.

**🔑 Before committing from a shared checkout, diff each file against the base.** The main
checkout's `AnalyticsService.php` held someone else's uncommitted KPI-widget WIP — and *that* WIP
was what introduced the PHPCS error I'd "fixed". Diffing caught it before it entered the PR.
See [[parallel-agent-worktrees]].
