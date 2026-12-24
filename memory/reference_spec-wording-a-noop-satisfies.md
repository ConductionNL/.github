---
name: spec-wording-a-noop-satisfies
description: "CORRECTED — I filed a false 'this field never existed' finding from a stale checkout and merged it. The absence-claim rule, plus the (still real) preservation-verb risk it was wrapped around"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-07-30T19:29:51.005Z
  hub: hub_gates-measurement-errors
  visibility: public
---

⚠️ **This file previously asserted that hydra's `cycles[].owner` and
`stages[].credential_owner` never existed. That was WRONG and the PR built on
it (hydra#406) was merged and then retracted (#412).** The fields are fully
implemented on `origin/development`. Rewritten 2026-07-30 to record what
actually happened, because the original version would have misled a future
session into re-filing the same false finding.

## 🔑🔥🔥 The real lesson: an absence claim is what a stale tree gives you free

I claimed a field did not exist, "verified" three ways, and every one of them
was the same mistake:

- `grep -rn 'credential_owner' scripts/` → nothing … in a working copy pinned
  to the branch `docs/adr062-rev4-kpi-split`
- `hydra_record.py` has no such argument … same stale copy
- a real produced record has no such key … a `hydra.json` dated **a month
  before** the fields shipped

On `origin/development`: `hydra_record.py` writes `owner` in `init_cycle()`,
defaults `credential_owner` / `credential_name` from
`HYDRA_STAGE_CREDENTIAL_OWNER` / `_NAME`, `--require-attribution` exits 1 on an
empty owner, and `stage-guard.sh` + `credentials.sh` carry the wiring. The task
claiming to have added them was correctly ticked all along.

**Rule, mechanical not vigilance-based: any "X does not exist" claim must be
evidenced by `git show origin/<default-branch>:<path>`, never by a grep of a
working tree.** A positive finding survives a stale checkout; a *negative* one
is manufactured by it. And the age of a log/artefact is evidence about *when*,
never about *now*.

🔥 I had caught this identical trap 90 minutes earlier on `NET_ADMIN` — where
the same stale copy nearly convinced me the egress fence was inert fleet-wide —
checked that one against development, and then walked straight into it again
because the second one *felt* like a fresh investigation. Catching a class of
error once does not inoculate you against it. See
[[failsoft-catch-hid-100pct-failure-and-unmerged-fix]].

## The preservation-verb risk is real, but it was NOT what happened here

Still worth knowing on its own: `"carry X through unchanged"`, `"SHALL continue
to record X"`, `"keep"`, `"preserve"` all pass their own review with an empty
diff. If the thing genuinely does not exist, such a task ships as a no-op and
is ticked green — same shape as
[[setup-work-in-boot-runs-every-request]]'s version gate whose key is
never written.

So the check is worth running — **but run it against the default branch.** In
this case "carry through unchanged" was the correct wording, and my "correction"
to `introduce` was the error. I rewrote a true spec requirement into a false one
and merged it.

🔑 A corollary that stayed true: don't add a field before something populates
it. An always-null `owner` reads as attribution while providing none.

## 🔑🔥🔥 And a THIRD time, hours later — this one a wrong TABLE, not a stale branch

I reported "no usable Claude credential exists on this host, exhaustively
verified" across three sources. All three queries were structurally incapable
of matching:

- searched `oc_openregister_objects` — **OpenRegister stores objects in
  per-schema physical tables** `oc_openregister_table_<register>_<schema>`;
  brokered credentials live in one of those
- searched Doriath by human label — **Doriath names application-owned secrets
  by the credential's UUID**, so a credential shown in the UI as `Claude CLI`
  has a row named `16f12a19-…`
- believed the resulting `count(*) = 0`

The credential was there the whole time, and the user had to send a screenshot
to correct me.

🔑 **A zero from a query aimed at the wrong table is indistinguishable from a
true zero.** Before believing `count(*) = 0`, prove the query CAN match:
run it with the filter removed and confirm the table is non-empty and holds the
kind of row you expect. A positive control costs one query and is the only
thing separating "not there" from "not looked".

🔑 Corollary for this codebase specifically: **never conclude anything about OR
data from `oc_openregister_objects`** — find the schema in
`oc_openregister_schemas`, then query `oc_openregister_table_<register>_<schema>`.

## Cost

Two merged PRs retracted in one session, both from the same stale checkout.
Same family as [[brokered-forge-path-traps]] and
[[api-green-is-not-ui-green]] — a plausible signal the plumbing
quietly invalidates.
