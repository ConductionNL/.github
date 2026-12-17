---
name: my-own-measurements-outran-their-evidence
description: "Four times in one session I reported a real defect with a WRONG measurement of it, and would have shipped something incomplete or redundant. The disease that produces false greens also produces false findings — check whether the ground moved, and whether someone already fixed it."
metadata:
  node_type: memory
  type: feedback
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-10T07:50:48.468Z
  hub: hub_gates-measurement-errors
  visibility: public
---

2026-08-08/09. A session spent dismantling false greens produced **four false
findings of my own**. In every case a real defect existed underneath; in every
case my *measurement* of it was wrong in a way that would have shipped
something incomplete, redundant, or actively misleading.

| I reported | reality |
|---|---|
| "~174 unconditional `test.skip(true)` fleet-wide" | **118 call sites, 114 GUARDED, 4 real.** `test.skip(true, …)` is Playwright's *skip-from-this-point* form; the condition lives at the CALL SITE. Wrong by ~2 orders of magnitude. |
| "35 inert inline `@var` in lib/, likely fleet-wide" | **0 inline `@var` of either form** on development. The 205 files with `@var` use property/method docblocks, which every tool reads. |
| "gate-19 misreads guarded skips — I'll fix it" | **Already fixed on `main`** by an overhaul that landed while I worked. Built + tested + sabotage-proved a duplicate before checking. |
| "schema_cache needs a migration" | True — but **one table of two**, and the worse bug was elsewhere: `clearSchemaCache()` used raw SQL with an UNPREFIXED table name, so it addressed a table existing under no configuration. **My fix would have created the table and left that path dead — a green migration over a still-broken feature.** |

🔑🔥 **The same disease that makes a check report success without measuring
anything makes a finding report a defect without measuring it.** A conclusion
that outruns its evidence does not care which direction it points.

**Three habits that would have caught all four:**

1. **Before fixing shared tooling, check whether it already moved.**
   `git rev-list --left-right --count origin/main...HEAD`. The tell I ignored:
   my merge conflict was in the MODULE DOCSTRING — that is what a rewrite of
   the area looks like, not an unrelated change.
2. **Before opening a PR, search for a branch/PR doing the same thing.**
   The tell that saved the fourth one: a branch named
   `fix/schema-cache-**tables**-migration` (plural) in a CI log's fetch output.
   Plural vs singular was the whole signal.
3. **Ask what ELSE is broken near the defect.** Creating a missing table is the
   obvious fix; it is not the whole fix if the caller addresses the table by a
   name that can never resolve.

⚠️ **Report the correction where the wrong claim was READ, not only to the
user.** Three of these had been relayed into issues, PR bodies or briefings;
each needed a comment on the artefact itself, or the next reader acts on the
false number.

**How to apply:** when a finding is yours and the fix is yours, treat your own
count with the suspicion you would apply to a green build — *what would make
this number wrong?* Then check for a duplicate before writing code, not after.

## 5th instance — 2026-08-10, and the user caught it, not me

I re-derived shillinq's ADR-037 `required`-concatenation defect from scratch —
Newman 400 → seed skips → `deepMergeConfig()` → 14 unsatisfiable schemas — and
was mid-`Edit` on `SettingsService.php` when the user asked *"check if another
agent didn't fix this on another branch"*. It was **already fully covered**:
issues #471 → #485 (18 schemas, filed the previous day), `tests/validate-seeds.js`,
wired into CI as `check:seeds` at a BASELINE ratchet, and #484 had already taken
the count 74 → 51.

Worse: **#485 explicitly names two false fixes, and I was about to ship one.**
"Union-deduping is a false fix — these lists are divergent, not duplicated;
dedupe leaves both spellings required." An earlier attempt at the other false
fix (giving a seed both keys) had already been made *and reverted*.

Two tells I walked straight past:
- I searched fragments for the defect but **never searched the issue tracker**
  for the defect's name. One `gh issue list | grep -i fragment` was the whole gap.
- A `head -20` on a sorted `git ls-files` cut off before `tests/`, so I declared
  `tests/validate-seeds.js` "does not exist in the repo" and called the
  operator instruction dead. **It existed.** A truncated listing manufactures an
  absence exactly like a wrong lookup does — same disease as the seven false
  "X doesn't exist" claims in [[spec-wording-a-noop-satisfies]].

🔑🔥 **A defect I can derive cleanly from first principles is exactly the kind
someone else already derived.** Elegance of the diagnosis is evidence of
*findability*, not of novelty. Search the tracker for the defect's NAME before
writing the fix — issues are the cheapest duplicate-check there is, and they
also carry the *rejected* fixes, which no amount of reading the code reveals.

Related: [[stale-checkout-made-me-fix-a-gate-ci-never-runs]],
[[gate-9-admin-rule-never-matched-a-real-guard]],
[[judging-whether-a-branch-is-really-unmerged]].

## 🔥🔥🔥 2026-08-11 — an inference from PROSE, relayed to the user as a MEASUREMENT

shillinq #511 / ADR-062 Cluster-B pilot. I told Ruben: *"live
`ARInvoice.customerId` holds a customer code `DEB-0001`, not a UUID — the pilot
never took effect."* **He decided to retire the pilot on that.** It was false.

`DEB-0001` is the value of **`CustomerMaster.customerId`** — the customer-code
property on the *customer* record. A different field. The chain: a description
string reading `"FK to CustomerMaster.customerId."` plus a neighbouring
property's example **manufactured a fact between them**, and it was relayed
upward as though measured.

**Every seeded `ARInvoice.customerId` is UUID-shaped and resolves. Zero are
code-shaped.** One query would have shown it.

🔑🔥 **The direction inverted completely.** The pilot is not never-shipped, it is
**HALF-shipped** — data live, consumer live, *declaration inert*. So:
- deleting the test would have destroyed the **only written record** of the
  invariant, and
- a **shipping access-control decision depends on it**:
  `PortalContributionProvider.php:282-283` scopes `salesInvoices` by
  `customerId → customerMasterId`, and its docblock rests a **cross-administration
  isolation** argument on the object UUID being globally unique *"unlike the
  per-administration customer CODE"*. Nothing declares or checks it.
- Because the data is already UUIDs, the fix is **declaration-only, ~20 lines, no
  migration** — cheaper than the deletion it replaced.

🔑🔥 **A false premise does not stay in the thread — it becomes a DECISION.** The
guardrail that saved this was telling the agent *"stop and tell me if you find
the pilot did take effect"*; it found three proofs and stopped. **Build that
escape clause into any instruction that rests on one load-bearing claim.**

🔑 Same family as [[spec-wording-a-noop-satisfies]] and
[[authoring-the-spec-you-were-sent-to-check-against]]: **prose about
code is not evidence about code.** Read the DATA and the CONSUMER.
