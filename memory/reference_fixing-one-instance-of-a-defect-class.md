---
name: fixing-one-instance-of-a-defect-class
description: "Closing #1216 fixed ONE aggregation; the identical placeholder defect sat in 54 more for weeks. Count the class before closing the instance — and when bulk-editing indented files, a shorter-indent pattern is a substring of a longer-indent line."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-26T13:21:21.930Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

shillinq, 2026-08-26. I closed [[four-layers-agreed-on-a-shape-none-of-them-produced]]
by fixing `committedVsRealisedPerBudgetLine`. **The identical defect was in 54
other aggregations, and I only found them because I went looking for something
else.**

`administrationId: "@self.administrationId"` — `PlaceholderResolver` acts only
on values starting with `$`, so an `@` value is returned UNCHANGED and the
filter runs as a literal string comparison matching nothing. Every one of those
aggregations returned an empty result with HTTP 200.

🔑 **Closing an issue is not closing a defect class.** The fix was right; the
scope was one. Before closing, run the predicate that FINDS the defect across
the whole repo and report the count — not the one you were handed.

⚠️ **My own count of the class was wrong twice.** First 17 (I had only scanned
join-declaring aggregations), then 55 (only top-level `filter`), and the gate I
finally wrote measured **84** of the wider `@self.*` family. 🔑**A number a
CHECK computes beats a number you derived beside it** — write the gate first and
read its output as the inventory.

## The bulk-edit trap that cost a revert

Editing 22 JSON files, I used `replace_all` on
`              "administrationId": ...,` (14 spaces).

🔴🔥 **A 14-space pattern is a SUBSTRING of a 16-space line.** It matched both,
removed 14 spaces + the content from the deeper ones, and merged the leftover
indentation into the following line — 27 removals where 14 were intended,
including 3 sites that were not targets at all. The JSON stayed **valid**, so
every parse-based check passed over mangled formatting.

What caught it: a **tree diff of the parsed JSON against `HEAD`**, asserting
every difference was a REMOVED key named `administrationId` *inside*
`x-openregister-aggregations`. That found both the over-match and the
out-of-scope removals; `git diff --stat` and "JSON is valid" found neither.

🔑 **The reliable formulation includes BOTH newlines and re-emits the anchor:**
`"filter": {\n<indent>"key": val,\n` → `"filter": {\n`. Leading-`\n`-only
(`\n<indent>"key": val` → ``) silently ate a newline and merged lines.

🔑 **Verify a bulk edit by re-parsing and diffing the STRUCTURE, per file, every
time** — not by eyeballing a diffstat.

## Two tiers in the gate, not one

The guard hard-fails on the tenant keys (all removed, zero tolerance) and
ratchets the rest of the `@self.*` family at its measured count. Those others
mean "this object's field" (`@self.id`) — deleting them would WIDEN the
aggregation, so they need the placeholder *implemented*, not removed. One gate,
two verdicts, because they are two different defects wearing one spelling.

⚠️ **Order is load-bearing:** these aggregations returned NOTHING, which is the
safe direction. Removing a declared tenant filter without a caller that supplies
one turns that into EVERYTHING. Caller and declaration must land together.

## Half-fixing a broken declaration is worse than leaving it broken

Same programme, 2026-08-27. shillinq's aggregations were ALSO written in a
vocabulary the engine never reads — `AggregationRunner::run()` consumes exactly
nine keys (`field filter from groupBy join metric metrics select where`), and
`operation`/`source`/`sum`/`operations`/`expression` are read by nothing. 265 of
268 declarations could not compute a value.

Renaming `operation` → `metric` looked like a clean mechanical translation.
🔴🔥 **It produced a plausible WRONG NUMBER**, because
`normaliseGroupByFields()` opens with `if (is_array($groupBy) === false) return
[];` and 42 of them declared `"groupBy": "status"` as a STRING. Measured live,
one aggregation at three stages:

| stage | response |
|---|---|
| before | `{"metric":"","field":"status","value":null}` |
| `operation`→`metric` only | `{"metric":"count","value":8}` ← **wrong** |
| + `groupBy` as an array | `{"groups":[{"key":"active","value":8}]}` |

`8` was the grand total of all services, dressed as a per-status count. **An
empty table is noticed; a plausible total is not.** When translating a
declaration into a grammar the engine reads, every key has to be checked — the
ones you did not think about are the ones that silently degrade.

🔑 **This is the argument against "just add aliases to the engine".** One change
would have made 219 declarations start returning data at once, with nothing
verifying any of the numbers.

## Ask who READS it before counting it as debt

Of 263 declarations, only **67** are referenced anywhere outside
`lib/Settings` — **196 are never read at all**, and only **64** are both
consumed and broken. The 46 I translated were all in the unconsumed set: correct
now, but moving nothing a user sees.

🔑 **"265 broken" and "64 a user sees empty" are different programmes.** Measure
consumption before prioritising, and say plainly when a fix changes nothing
visible. A declaration nobody reads is cheaper to delete than to translate.

## A docblock that NAMES an annotation re-declares it

2026-08-27, openregister#2899. I removed `@covers` from ten test classes and
wrote docblocks explaining why. One of them contained the literal method-scoped
form in prose. **PHPUnit parses class docblocks**, read my comment as real
metadata, and failed all six PHPUnit cells with `"…" is invalid`.

Then, writing the comment that explains this trap, I put the same literal string
in again. Caught it before pushing, but only just.

🔑 **Prose inside a parsed region is not inert.** Name an annotation without its
at-sign, or the documentation becomes the defect it documents. The same is true
of anything else that scans comments — `@spec` gates, `@todo` collectors,
coverage metadata.

⚠️ Not every mention breaks: a bare `@covers` in backticks parsed harmlessly for
months in a sibling file. Only the *malformed* method-scoped spelling errored.
So this fails intermittently by spelling, which is why it survived review.

## Build the missing capability, do not widen the grammar

The same programme reached a real fork: 44 of 62 broken aggregations needed a
capability OpenRegister lacked, the largest single one being a **conditional
metric** (`sum WHERE side='debit'` — the debit/credit split every accounting
report needs).

The tempting shortcut was to teach the engine to read the app's invented keys
(`source`/`sum`/`operation`). That would have made 219 declarations start
returning data in one commit **with nothing checking any of the numbers**.

🔑 What shipped instead: `condition` as a **filter object**, reusing the existing
`applyFilter()`, plus `as` for the response key. One grammar, one implementation.
Adding a second string-shaped grammar is exactly how the app accumulated 265
declarations the engine could not read in the first place.

🔴🔥 **Writing the test found a defect in my own implementation.**
`getMetrics()` rebuilt each entry as `{metric, field}`, silently stripping
`condition` and `as` before the runner saw them — so a conditional sum returned
the UNCONDITIONED total. A plausible number, not an error. Must-fail control:
35.0 where 30.0 was required.

🔑 And the native SQL fast path had to **refuse** conditional specs rather than
attempt them: it aggregates every entry over the same rows and keys from
metric+field, so it would drop the condition and collide the aliases. Answering
wrongly and fast is worse than falling back.
