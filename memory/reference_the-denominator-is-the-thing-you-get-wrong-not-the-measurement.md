---
name: the-denominator-is-the-thing-you-get-wrong-not-the-measurement
description: "a fleet gate's false-positive rate was measured three times on repos that could not exhibit the class being claimed, and each time the discipline was right and the sample was wrong"
metadata:
  node_type: memory
  type: reference
  hub: hub_blast-radius
  visibility: public
---

🔴🔥**A RATE MEASURED ON ONE REPO IS A CLAIM ABOUT THAT REPO.** Building the
stale-fleet-app-id gate on 2026-09-09, the same error recurred **three times**,
each time with the mutation discipline done correctly:

| # | claim | why the sample could not test it |
|---|---|---|
| 1 | "zero false positives, no allowlist needed" | measured on dossiq, which holds **no cross-app OpenRegister register slug**. Frozen slugs are deliberately not renamed (renaming one ORPHANS the rows). Cost 10 findings across 3 repos. |
| 2 | comment skip is a **prefix** test (`*`) | dossiq writes block comments with leading asterisks. learniq does not, so 2 lines of correct prose read as stale bindings. Prose is a **stateful** question. |
| 3 | exclusion for an app's own former **id** | the same rule applies to its own former **namespace**, from `<namespace>` in `info.xml`. `Migrate*` steps rewriting rows the app itself wrote surfaced in 3 repos. |

🔑 The agent's own summary is the lesson: **"I keep getting the measurement
discipline right and the denominator wrong."** Mutation-checking proves a rule
does what it says; it says nothing about whether the sample could have shown you
the rule is incomplete.

⚠️ **The baseline moved 60 → 63 and had to be published as a CORRECTION**, not
quietly replaced. Two repos reported clean stayed clean **for a reason nobody had
checked**.

## 🔑 A suppression rule scoped too widely under-reports where people were careful

Gate-114 accepted a stale name if the successor appeared **anywhere in the same
file**. So a file whose COMMENT explained why a lookup was deliberately left
alone became invisible to the gate: launchpad reported 1 finding where 8 were
fixed and 2 remained. **Documenting a known gap turned the check off.** Fixed by
scoping the accept to the same *statement* (the unit real dual registrations
occupy) with prose never vouching. Line-scoped would have flagged the legitimate
newest-first fallback arrays.

⚠️ A mutation written to test "prose never vouches" **blanked** the comment lines
instead of including them, so it tested nothing and passed →
[[inverting-a-polling-matcher-proves-nothing]]. 2 of 10 mutations
needed correcting before they proved anything.

## 🔑 A DOCSTRING IS NOT A GUARD, ESPECIALLY OVER A CONSTANT THAT LOOKS WRONG

Gate-114's namespace map carries `"OpenBuilt": "Buildiq"` — buildiq's real old
namespace, which reads like a typo for `OpenBuild`. The only thing protecting it
was a docstring saying every pair was read from that app's composer.json history
and never inferred.

⚠️ **Someone tidies the map, it still looks right, the gate still runs, and
buildiq's old namespace silently stops being detected fleet-wide.** There is a
test arm for it now, asserting the DETECTION rather than the literal.

🔑 The argument that makes it bite, from the agent that raised it: **the person
making that edit is the person who did not read the docstring.**

## ⚠️ `pkill -f <pattern>` MATCHES YOUR OWN WATCHER

`pkill -f run-helper-suites` killed the suite AND the monitor watching it, because
the monitor's command line contains the string it greps for. Both died with 144.
Measure the blast radius of a pattern before firing it, the same as any other
scripted edit.

## ⚠️ A COPY-WHOLE PORT SHOWS UP AS A COVERAGE DROP, NOT AS DEAD CODE

launchpad ported dossiq's `FleetAppId` helper **whole** for fleet consistency,
leaving four public methods with no caller and therefore no coverage. The
coverage guard failed the PR at **-4.26% on surviving-plus-added statements**.
Total-percentage coverage would have hidden it. That is the honest cost of a
copy-whole port and it is worth knowing before choosing one.
