---
name: register-baseline-public-is-not-anonymous-access
description: "'public' in a register/schema authorization block does NOT mean anonymous callers can read the data — measured, anonymous gets 0 rows from the OR object API even from schemas that explicitly grant public read. Don't escalate an IDOR finding to 'unauthenticated exposure' without probing."
metadata:
  node_type: memory
  type: reference
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-20T09:19:59.482Z
  hub: or-gotchas
  visibility: public
---

A register baseline listing `"public"` among the readers is **not** evidence
that unauthenticated callers can read the objects.

**Measured 2026-08-20** on the shared dev instance, same endpoint, admin
session vs no session:

| schema | grants `public` read? | admin | anonymous |
|---|---|---|---|
| `decision` | no | 28 | **0** |
| `conflict-of-interest` | no | 9 | **0** |
| `engagement-record` | no | 3 | **0** |
| `participatory-budget` | **yes** | 5 | **0** |
| `public-consultation` | **yes** | 11 | **0** |
| `board-evaluation` | **yes** | 2 | **0** |

🔑 **The control is the bottom three.** Schemas that *explicitly* grant
`public` read also return 0 anonymously, so the behaviour is **not
schema-specific** and the absence of a block explains nothing. The anonymous
request *does* reach OpenRegister — HTTP 200, real query against the same
register and schema id — it simply returns no rows.

**Why this matters:** during decidesk#741 I (and three subagents
independently) wrote that COI declarations and decisions were "readable by ANY
unauthenticated caller via OR's generic object API". That was **reasoning from
the baseline, not observation**, and it went into a commit message and a PR
body before I probed it. Adding the schema block is still right — it makes an
implicit, incidental closure **explicit** — but it is defence in depth, not
"closing an open door".

So: an IDOR between *authenticated* users is established from the code path.
Escalating it to *unauthenticated* exposure is a **separate claim needing its
own probe**, and the probe is two curls — with and without credentials — plus
a schema that grants `public` as the control.

⚠️ I never established *why* anonymous reads come back empty (it may be an
instance-level setting), so this says nothing about a differently configured
instance. Related: [[publicpage-does-not-mean-anonymous]]
(`#[PublicPage]` = "no NC session", not "anonymous"),
[[or-empty-authorization-block-is-open-omission-closes]],
[[list-is-not-an-openregister-action]].

An expression of [[patterns]]' one lesson: **check for the expected value, not
the absent one** — and **a property that cannot say NO is not evidence**.
