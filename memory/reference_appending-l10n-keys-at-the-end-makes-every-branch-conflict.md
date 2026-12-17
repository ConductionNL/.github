---
name: appending-l10n-keys-at-the-end-makes-every-branch-conflict
description: "Branches that append new strings at the end of l10n/en.json and nl.json all edit the same last line, so every parallel branch conflicts with every other and CI's l10n coverage check wants canonical sorted order anyway; insert keys in sorted order and resolve as a union"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

2026-10-04/05, portal-design lanes on dossiq and learniq. learniq#1700 conflicted twice and dossiq#3257 failed `l10n coverage (en.json)` and `test:l10n` for the same reason: each branch appended its keys at the end of `translations` in all four catalogues (`en.json`, `nl.json`, `en.js`, `nl.js`), so all of them touched the same last line (plus the trailing comma).

- dossiq: `npm run test:l10n:write` sorts the catalogue into canonical order; no key added or dropped.
- learniq: a lane wrote `resolve-l10n.py`, which takes the union of both sides and then verifies no development key, own key or development value was lost.
- Resolve the `.json` as a union, check no key has different text on the two sides, then regenerate the `.js` with the repo's own script (`npm run l10n:build`), never by hand.
- Related lesson from the same week: four lanes in a row failed `check:schema-l10n` because new schema titles and descriptions need catalogue entries; it is not covered by `check:strict` or `npm run lint`.

Related: [[two-checks-over-one-artefact-can-be-mutually-unsatisfiable]] [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]]

**17 Oct 2026, combined builds:** when a measuring lane merged several builder branches into one temporary build branch, pipelinq's l10n files let the LAST branch overwrite every translation key, silently undoing other builders' Dutch strings, so copy verdicts in those rounds were suspect. dossiq was safe: its key-wise merge driver (`git config merge.l10n.driver 'node tools/merge-l10n.js %O %A %B %P'`, registered by `npm ci` via prepare) merges per key and fails loudly when two branches change one key differently. In nextcloud-vue every PR adding strings conflicted with the next in the same two catalogues; L32 opened #1770 to add the same driver. Any repo whose branches get combined (integration batches, live rounds) needs this driver registered in every clone.
