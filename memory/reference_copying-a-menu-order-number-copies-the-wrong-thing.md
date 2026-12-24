---
name: copying-a-menu-order-number-copies-the-wrong-thing
description: "ADR-114 fixes the RELATIVE footer sequence, not the numbers, so copying another app's menu `order` value places the entry correctly only if that app runs its footer at the same numbers."
metadata:
  node_type: memory
  type: reference
  originSessionId: 7f52edaa-f610-4493-8e8f-48057a1330dd
  modified: 2026-09-03T12:12:48.111Z
  hub: hub_ci-probe-design
  visibility: public
---

Porting dossiq's Store page to pipelinq 2026-09-03, I carried its
`"order": 92` across. gate-107 app-chrome:

> the footer group reads "Store > Documentation > Reports > Features &
> roadmap", and ADR-114 Decision 1 orders it "Documentation > Store > Reports
> > Features & roadmap". The RELATIVE order is the rule, not the absolute
> numbers.

dossiq runs Documentation at **90**, so 92 follows it. pipelinq runs its footer
at **160 / 200 / 230**, so 92 put Store in front of everything. The correct
value there was 180.

🔑 **The number encodes a relationship to ITS OWN app's neighbours.** Before
copying any `order`, read the target app's surrounding entries. ADR-114's
canonical set is Documentation 90, Store 92, Reports 95, Features & roadmap
100 — but an app already running other numbers only has to keep the SEQUENCE.

🔴 **The note I wrote caught it and I did not read my own note.** The manifest
`_note` said "between Documentation (160) and Reports (200)" while the value
did the opposite. When a note states a relationship, CHECK THE VALUE AGAINST
IT — a note and a value that disagree is a bug one of them already found.

⚠️ gate-107 is full-tree and landed on `.github` main mid-session, so it
reddens branches cut before it and is invisible to a vendored gate package —
see [[a-stale-vendored-gate-package-invents-failures-and-hides-one]] and
[[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]].

Related: [[app-chrome-seven-items]], [[a-removals-waiver-is-not-permission-to-delete-the-page]].

**Since ADR-126 (merged 2 Dec 2026)** the canonical footer set above is out of date: only Documentation stays in the footer, and Store, Reports, Features & roadmap, Flows (in that order) go in `section: "settings"`. The lesson holds: only the relative order counts. See [[advanced-foldout-order-and-main-menu-for-daily-work-only]].
