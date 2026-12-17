---
name: name-the-identity-that-made-the-write
description: "A reproduction is only as strong as the identity that made it; I pushed \"any authenticated user\" for a write that required the Nextcloud superuser"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-10T19:39:23.752Z
  hub: hub_ci-probe-design
  visibility: public
---

I sent Ruben a push notification saying a draft-publish write was open to **any
authenticated user**. It was not. The write had been made as the Nextcloud
superuser `admin`. In the same session a `decidiq-administrators` member had
been refused 403 on the same path, and I had that result in front of me.

The gap between those two sentences is the whole severity of the finding.
"Any authenticated user can publish a decision" is an incident. "A superuser
can write a field directly" is a documented platform exemption.

**Why:** a reproduction carries an identity, and the identity is load-bearing.
Dropping it turns a measurement into a headline. It is the same failure as
[[i-asked-for-a-subset-and-then-reasoned-about-the-whole]], moved from scope to
principal: I probed with the most privileged account available, then described
the result as though it held for the least privileged.

**How to apply:**

- State the account and its groups in the same sentence as the finding, always.
  Not "the write succeeded" but "the write succeeded as `admin` (group: admin)".
- Before claiming a permission boundary is open, probe with the LEAST privileged
  principal that should be refused. A superuser success proves almost nothing,
  because superusers bypass most guards by design.
- A 403 for one principal and a 200 for another is not a contradiction to
  resolve later. It is the finding, and the pair belongs in the report.
- Raise the alarm level to match the principal. Reserve a push notification for
  a boundary that an ordinary account crosses.

The subagent caught this and stopped rather than ship the guard I had approved
on the strength of it. Taking the correction cost one verification; shipping the
push cost more, because a downgrade never reaches as far as the alarm did.

Related: [[a-live-schema-row-is-not-a-claim]] ·
[[a-name-match-between-schemas-is-not-a-duplicate]] ·
[[or-property-authorization-exempts-superusers]]
