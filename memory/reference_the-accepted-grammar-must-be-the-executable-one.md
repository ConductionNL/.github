---
name: the-accepted-grammar-must-be-the-executable-one
description: 24 fleet notification filters were accepted at save time and matched nothing at run time, because one grammar was enumerated twice and the two disagreed
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

# When a validator and an executor each own a copy of the grammar, they drift — and the drift is silent

**Found 2026-08-22** during the ADR-098 fleet task inventory. Fixed in ConductionNL/openregister#2794 (spec: #2791, issue #2787).

## What happened

`ScheduledFilterEvaluator` executed four operators (`equals|notEquals|withinNext|olderThan`).
`NotificationAnnotationValidator::validateScheduledFilterEntry()` opened with **"Scalar shortcut: always accepted"** — `if (!is_array($spec) || !array_key_exists('operator',$spec)) return [];` — so ANY array without an `operator` key passed validation. At run time the evaluator then compared that array to a scalar field with `===`. **Accepted, then false forever.**

**24 filter entries across 23 rules in 3 apps had never fired**: every deadline rappel in decidesk (18), shillinq's contract + AP reminders (4), openconnector's job-overdue (1 rule/2 entries). Three teams had each invented a dialect the grammar could not express — a bare list for membership, an `all` combinator with `notIn`/`before`, and the key `op` with `lt`.

## The lessons

- 🔑 **Two enumerations of one grammar WILL disagree, and the failure mode is silence.** The fix is structural: one `ScheduledFilterParser`; the validator reports its errors, the evaluator walks its AST. "A shape the validator accepts but the evaluator cannot run" becomes a contradiction, not a bug that recurs.
- 🔑 **Three teams inventing the same missing feature is a signal about the grammar, not about the teams.** 18 rules wanted `in`; adopting bare-list-as-`in` and `all`/`any` revived 22 of 23 rules with **no edit in any app**.
- 🔴 **A validator that cannot block is not a control.** `SchemaMapper::validateNotificationsAnnotation()` (`lib/Db/SchemaMapper.php:1364-1381`) calls the validator and **DISCARDS its errors** by design (a malformed optional annotation must not abort a register import). I initially wrote "a strict validator would have blocked these" — it would not have. **Only the Hydra gate can block.** Check what consumes a check's output before claiming it enforces anything.
- 🔑 **An ambiguous date operator is dangerous by default.** `before "P7D"` reads equally as "a week from now" and "a week ago"; the past direction is spelled `-P7D` and there is no unsigned past form.
- 🔑 **Empty `all` matches, empty `any` does NOT.** "Any of nothing" is false; the other choice silently widens a rule to the whole table.
- 🔑 **`overdue` must be DERIVED, never stored.** decidesk's `actionOverdue` filtered `taskStatus:'overdue'` while nothing ever wrote it (analytics derived it at read time) — dead for a second, independent reason. Fixed in decidiq#846.

## How to check this class of defect

Replay the real corpus through the real class, not a reimplementation:
`60 of 61 fleet scheduled filters parse; the 1 rejection is exactly openconnector's op/lt`. And prove a guard fails on the defect before trusting it green.

Related: [[a-check-that-did-not-run-looks-exactly-like-one-that-passed]], [[human-workflows-on-or-flow]]

## The sweep kept finding more — 64 broken rules, four sub-classes

The scheduled-filter defect was one symptom. `created`, `updated` and `scheduled` triggers each take a **different shape for the same idea**, and nothing rejected the wrong one:

| class | count | shape used | what happens |
|---|---|---|---|
| scheduled filter, unsupported dialect | 24 | bare list / `all` / `op` key | accepted, **never matches** |
| created filter, scheduled's map shape | 4 | `{field: value}` map | `createdFilterMatches` finds no `field` key → **never matches** |
| updated trigger carrying `filter` | 15 | `filter` instead of `condition` | `filter` is ignored → **fires on EVERY update** (spam, the opposite failure) |
| updated `condition`, unsupported operator | 3 | `isNotEmpty`, `in` | falls through to false → **never matches** |
| shillinq string triggers | 21 | `"trigger": "booking.confirmed"` | engine has no such concept → **never matches** |

🔑 **Check every trigger type, not the one you found.** I found 24, fixed them, then swept `created` (+4), then `updated` (+18), then string triggers (+21).
🔑 **`updated` condition grammar** = `{field, operator: changed|equals, value?, from?}` — and `equals`+`from` gives exact-transition semantics where the lifecycle admits ONE predecessor (10 of decidesk's 15 qualified).
🔑 **A `transition` trigger matches by ACTION NAME** — useless when a lifecycle declares anonymous `{from,to}` pairs, which decidesk's do.
🔴 **Two tests enshrined the defect** (procest asserted `status:'open'`; shillinq asserted the dead rule was `enabled` with the ignored filter). **Rewrite such a test to assert the INVARIANT** — "live with an executable filter, OR off with a documented reason" — so both good states pass and the broken one fails. Prove it by reintroducing the defect.
🔑 **Honest-and-disabled beats half-right**: where a condition genuinely cannot be expressed (`statusCode >= 400` with no numeric operator; `criterium AND kind` with no combinator), disable + `_note` the blocker rather than substitute a narrower rule that looks right.

## Follow-through 2026-08-22: app-defined events, and a wrong bisect I had to retract

**shillinq#1193 resolved** — the engine now dispatches app-defined trigger events (openregister#2802 + shillinq#1197). `"trigger": "booking.confirmed"` or `{"event": ...}`; `dispatch()` already took a string, so no new API.
🔴 **`matches()` declared `array $triggerSpec`, so a bare-string trigger threw a TypeError MID-DISPATCH** (strict_types, uncaught by the listener) — one malformed rule could kill a whole schema's notifications. Worse than "never fires". Param is now `mixed`: annotation data is untrusted input.
🔑 **The dot is the safety property, casing is style.** My first rule demanded all-lowercase and rejected `lifecycle.optIn`; a validator that refuses a safe name is one people route around. Relaxed → shillinq went 7 → 10 valid with no app edit.
🔑 **Adopt an invented dialect only when SEVERAL teams converged on it.** 24 scheduled filters = 3 teams, same shapes → adopt. shillinq's 21 = ONE app drifting FIVE ways (dotted / colon / camelCase / reserved word / comma-list / `{{stub}}`) → converge the call sites instead.
🔑 **A "rule" can be a design sketch in the wrong slot**: `onTriggerEventFired` had `{{triggerType}}`, `{{channels}}` and five non-dialect keys — it described what a user-configured OBJECT contains, not a rule dispatched FOR the schema. Removed; design preserved verbatim in a `_note`.

### 🔴🔥 I attributed an E2E regression to the wrong commit (openregister#2799, closed as dup of #2801)
- I bracketed with workflow-run **creation** timestamps and found one commit inside (`aa886cb37`, PHPStan-2). The other session used **job** timestamps — a tighter window that EXCLUDED it — and had an error message naming the mechanism (`RegisterScopedSchemaResolver`, from #2774). **Proximity on the failing code path is not causation.**
- 🔑**I over-read my own bisect**: pinning to `aa886cb37^` predated ALL THREE candidate commits, so green proved the RANGE, not the culprit. The discriminating run (revert ONLY the suspected file on current development) came back still-red → suspect exonerated.
- 🔑**`additional-apps` does `git clone --branch <ref>` and CANNOT resolve a raw SHA** — the first pin died before any test ran and reported plain failure. **No `N passed` line ⇒ it did not run**; inconclusive and red look identical.
- 🔑 Keep a **known-green pin** as a reference branch so a candidate fix is diffed against something that passes.

### The third test this session that asserted a defect
procest pinned `status:'open'` · shillinq pinned a dead rule as `enabled` · shillinq pinned `'{{triggerType}}'` as "the canonical interpolation token". Each rewritten to assert the INVARIANT, each verified to fail when the defect returns.
🔴 **My first rewrite was itself wrong**: I widened a `@self.` scan to the whole fragment, but `@self.` is still correct in `x-openregister-calculations` (`count(@self.channels)`) — I'd turned a real guard into a false positive. Re-scoped to notification blocks across every schema, anchored on schemas so it neither breaks when a block is removed nor passes vacuously.
