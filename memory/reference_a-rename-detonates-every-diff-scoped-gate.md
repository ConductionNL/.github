---
name: a-rename-detonates-every-diff-scoped-gate
description: "An app-id rename touches nearly every file, so every DIFF-scoped gate and the coverage ratchet fire at once — dossiq's gate-16 went from a handful to 102 findings and the ratchet failed on 325 untested statements"
metadata:
  node_type: memory
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-22T16:08:14.566Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Diff-scoped gates exist so legacy debt never blocks a PR (ADR-020). A **rename
defeats that by construction**: it edits nearly every file, so the app's entire
historical debt becomes "this change's debt" in one PR.

Measured on dossiq #1329 (`procest` → `dossiq`, 980 changed PHP files):

- **gate-16 spec-coverage: 102 changed methods missing `@spec`.** Outside the two
  new repair classes, *every* non-rename line in `lib/` and `src/` was a comment —
  yet the methods really did change (an `occ` command string inside a log array, an
  `APP_ID` constant), so the gate is correct and the debt is real.
- **Coverage ratchet: FAIL, −0.09% scoped.** `MigrateAppConfigKeys` +
  `MigrateUserPreferences` added 325 statements with **no tests**. The guard compares
  the touched files head-vs-base, so new untested classes sink it on their own.
- **php-cs-fixer: 74 files reordered.** `OCA\Dossiq` sorts *before*
  `OCA\OpenRegister` where `OCA\Procest` sorted *after*. Run `composer cs:fix`
  BEFORE pushing or you discover it in CI.

**How to pay gate-16 honestly.** Tag each method with the requirement it actually
implements. Where no requirement covers it, cite the capability spec **without an
anchor** (`openspec/specs/<cap>/spec.md`) — gate-16 accepts that, gate-46
dereferences anchors so a fabricated one fails loudly, and a *mismatched* anchor is
worse than none: it claims conformance to a requirement that says nothing about the
method. Generate anchors from the real headings —
`#requirement-` + heading lowercased, non-alnum → `-`.

**Run the checkers locally instead of guessing** (~seconds each, vs a CI round-trip):

    HYDRA_GATE_BASE_REF=origin/development python3 <gates>/scripts/lib/check_spec_coverage.py .
    python3 <gates>/scripts/lib/check_spec_anchors.py /tmp/out.log <files...>   # empty log = clean

with `<gates>` = the hydra-gates checkout (`.github/hydra-gates`). gate-16 prints a
terminal `# count=N`; gate-46 writes findings to the log path it is given.

🔑 **A gate scoped to "what changed" is really scoped to "what you touched" — and a
rename touches everything.** Budget for the whole legacy backlog of every
diff-scoped gate, and write the tests *with* the migration, not after.

Related: [[a-diff-scoped-gate-passes-by-not-looking]],
[[an-app-id-rename-orphans-per-user-preferences]],
[[a-cross-app-id-reference-is-a-runtime-lookup]],
[[fleet-iq-renaming]]
