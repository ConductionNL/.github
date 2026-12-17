---
name: failsoft-catch-hid-100pct-failure-and-unmerged-fix
description: "Two fleet-wide bugs firing on EVERY OpenRegister object write (2026-07-29) — OR metrics never recorded once because a fail-soft catch hid a 100% insert failure, and an openconnector fix that existed only on a stale local branch and was never merged."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-30T14:54:16.389Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

Both found while profiling a hermiq chat turn; both fire on **every OpenRegister
object write, fleet-wide**. Neither is hermiq's.

## 🔑🔥 A fail-soft catch can hide a 100% failure rate

`OpenRegister\Service\MetricsService::recordMetric()` passed its column map to
`$qb->values()` **wrapped in an extra array**:

```php
->values(values: [[ 'metric_type' => $qb->createNamedParameter(...), … ]])   // WRONG
->values(values: [  'metric_type' => $qb->createNamedParameter(...), … ] )   // right
```

Doctrine's `values()` takes a FLAT `column => parameter` map. Nested, each value
is an array rather than a parameter → every insert rejected with **"Only
strings, Literals and Parameters are allowed"**.

The catch is fail-soft *by design* ("metrics recording failures should not break
application functionality"), so the only symptom was a log line per object
write. **`oc_openregister_metrics` had never been written to at all** — a 100%
failure rate that read as noise. After the fix it started accumulating rows
immediately (10 errors/turn → 0).

🔑 When a fail-soft handler logs on *every* invocation, that is not noise — it
is a feature that has never once worked. Check the table, not the log level.
🔑 Every other `->values()` call in that app used the flat form; the outlier was
the bug. Grep siblings before assuming the API is odd.

## 🔑🔥 A fix can exist and still never have shipped

`openconnector`'s `EventService::createEventMessage()` wrote the source event's
UUID into `eventId`. Per the `event_message` schema, **`event` is the UUID FK**
(string/uuid) while **`eventId` is an explicitly LEGACY INTEGER** (cleanup
tracked at oc#821) → `Property 'eventId' should be type 'integer or null' but is
'string'` → every event message rejected, two logged exceptions per object write.

⚠️ The corrected code **already existed**, with a full explanatory comment, on
the local branch `chore/ncvue-beta190` — **233 commits behind development and
never merged**. `origin/development` still carried the bug, which is why the
exception kept firing everywhere. Finding a fix in a working tree does NOT mean
it shipped: `git show origin/development:<path>` before concluding it is fixed.
Same family as [[semrel-green-release-publishes-nothing]].

⚠️ **The inverse bit me on 2026-07-30 and is just as expensive.** Reading a
*stale checkout* nearly made me file the opposite false finding: the main
`hydra/` working copy sat on `docs/adr062-rev4-kpi-split`, where
`BASE_DOCKER_FLAGS_WITH_CAPS` has no `NET_ADMIN` — so `hydra_setup_egress`
warns and returns 0, and 3,953 historical stage logs carry
`NET_ADMIN capability not available` against only 69 with the fence applied.
That reads exactly like "the egress fence is inert fleet-wide". On
`origin/development` it is false: `orchestrate.sh:654` grants `--cap-add
NET_ADMIN`, the warn-and-continue path is gone, and `agents/base.yaml` already
documents the whole thing as a PO decision dated 2026-07-27. The log skew was
pre-decision history.

🔑 **A working copy is a branch, not the truth — in both directions.** Check
`git rev-parse --abbrev-ref HEAD` on the checkout you are grepping *before*
building an argument on it, and confirm against
`git show origin/development:<path>`. Age of a log file is evidence about
*when*, not about *now*.

🔥🔥 **I then made the SAME mistake 90 minutes later and shipped it.** Same
stale `hydra/` checkout, same grep habit: I claimed `cycles[].owner` and
`stages[].credential_owner` did not exist, rewrote a spec requirement from
"SHALL continue to record" to "this is new behaviour", closed a task on that
basis, and **merged it** (hydra#406, retracted by #412). On `development` the
attribution is fully implemented — `hydra_record.py` writes it, `stage-guard.sh`
enforces it, `--require-attribution` exits 1 without it. My "real record" proof
was a hydra.json dated a month before the fields shipped.

🔑 Catching a class of error once does NOT inoculate you against it — I caught
NET_ADMIN and then walked straight into the identical trap because the second
one *felt* like a fresh investigation rather than a repeat. Make the check
mechanical, not vigilance-based: **for any "X does not exist" claim, the
evidence must be `git show origin/<default-branch>:<path>`, never a grep of the
working tree.** An absence claim is exactly the kind that a stale tree
manufactures for free.

🔑 **Fix both sides of a field rename.** Two Notificaties readers took
`$messageData['eventId']` and passed it to `findNotificatiesEvent(?string)`,
which does `find(id: …)` — a UUID lookup. They wanted the UUID too, and only
looked correct because no message was ever persisted for them to read. Fixing
only the write would have traded a write bug for a read bug.

Commits: OR `5776ad3a1` (`fix/metrics-insert-nested-values`), openconnector
`827c5316` (`fix/event-message-legacy-eventid`) — both worktrees off
development, neither pushed.
