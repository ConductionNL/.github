---
name: two-fragments-claiming-one-number
description: Parallel sessions numbering register.d fragments independently both picked 78, making the additive apply order ambiguous — the one thing the numbering exists to fix.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

decidiq `lib/Settings/register.d/*.json` fragments are applied in sorted filename
order, and later fragments supersede earlier ones. Two sessions working the same
backlog both cut `78-…`: `78-decision-carries-the-brc-besluit-fields.json` and
`78-one-consultation-schema.json`.

Nothing failed. Sorting still produced *an* order, just not a stated one, and a
supersession fragment that lands on the wrong side of another one silently wins
or loses.

🔑 **Before adding a fragment, `git fetch` and list `register.d/` at
`origin/development`, not at your branch point.** The number you picked when you
branched may already be taken by something merged since.

🔑 Renaming later is cheap (`git mv` + the path in `appinfo/info.xml`), but only
if you notice. Nothing reports it.

Related: [[check-for-a-parallel-fix-before-building-one]],
[[a-pr-check-tests-the-merge-not-your-commit]].
