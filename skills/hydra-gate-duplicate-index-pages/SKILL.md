---
name: hydra-gate-duplicate-index-pages
description: Detect duplicate `type:"index"` pages in an app's effective manifest — pages differing only by a hardcoded filter, default filter, or column order, duplicating a schema already indexed elsewhere; the role-lens-as-page anti-pattern ADR-097 Decision 5 names. Builds the effective manifest and groups `type:"index"` pages by lower-cased `(register, schema)`; more than one page per pair is a candidate. Ratchet-scoped vs `HYDRA_GATE_BASE_REF` per ADR-020, matching gate-52's model — growth FAILs, pre-existing WARNs (never blocks), no base ref = WARN-only. No exclude-reason escape hatch — sanctioned fixes are `menu[].query` (preset) or an `authorization` `match` clause (scoped), per ADR-097 Decision 5. Fail-closed on missing tooling. Gate 68. Observed 2026-08-19 on shillinq — 27 duplicate pairs, 64 duplicate pages, worst case `subsidie` ×6. Invoked by the builder before push (Rule 0b), the reviewer's mandatory block, and the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, manifest, navigation, ratchet, adr-097, adr-020, adr-037, adr-044]
---

## Purpose

ADR-097 Decision 5 names the failure hrmq exhibited: 18 of hrmq's 64 menu
entries were the same schema indexed once per role — `MijnUren` / `Timesheets`
/ `TimesheetApproval` / `TeamUrengoedkeuring` are one query rendered four
times, because row-level RBAC was never configured and neither of the two
mechanisms already built for this — `menu[].query` for a preset filter, an
`authorization` block `match` clause for a scoped one — was used. Decision 5
shipped ahead of the rest of ADR-097 as gate 68, because the pattern is
checkable in isolation and worth measuring fleet-wide before the wider
`navigation-budget` gate (ADR-097 Decision 8) lands.

## Check

The gate lives inline in the `conduction/hydra-gates` runner (Gate 68); the
validator is the package's `scripts/lib/check_duplicate_index_pages.js`.
Logic:

1. Assemble each app's EFFECTIVE manifest — base `src/manifest.json` +
   `src/manifest.d/*.json` fragments (ADR-037) + `src/menu-layout.json`
   relocations (ADR-044) — via the same vendored `build_effective_manifest.js`
   pipeline gate 30 (`effective-manifest-crossref`) uses, so a page's
   route/config is read as rendered, not as authored.
2. Collect every `pages[]` entry with `type:"index"` and read its
   `config.register` / `config.schema`.
3. Group pages by the lower-cased `(register, schema)` pair. A pair with more
   than one page is a candidate — the pages differ only in a hardcoded filter,
   a default filter, or column order, none of which OpenRegister needs a
   second page to express.
4. Ratchet vs `HYDRA_GATE_BASE_REF`, mirroring gate-52's custom-widget-ratchet
   model: build the same effective manifest at the base ref and count
   duplicate pairs there.
   - **Growth** (head count > base count) FAILs.
   - **Pre-existing** (a pair duplicated at both head and base) WARNs — it
     does not block, but it is reported every run so it stays visible.
   - **No base ref available** (`HYDRA_GATE_BASE_REF` unset, or the ref does
     not resolve) — the gate runs WARN-only: every candidate pair is reported
     but nothing fails, because there is no baseline to ratchet against.
5. No exclude-reason escape hatch. Unlike most gates, there is no
   `@duplicate-index-pages exclude <reason>` marker — the sanctioned fixes are
   structural (see below), and Decision 5 treats "we need both pages" as a
   claim to disprove, not a comment to accept.
6. Fail-closed: a missing vendored helper (`build_effective_manifest.js`,
   `check_duplicate_index_pages.js`) or an unresolvable dependency FAILs the
   gate outright — it never degrades into a silent pass on broken tooling.
7. The gate always emits a completion marker, passing or failing:
   `[duplicate-index-pages] findings=N`, where N is the count of candidate
   pairs at head (WARN + FAIL combined) — so a clean run is visible as
   `findings=0`, not silence.

### Observed baseline

2026-08-19, shillinq: 27 duplicate `(register, schema)` pairs across 64
duplicate index pages — the worst is `subsidie`, indexed six separate times.

## Fix action

For each duplicate pair, collapse to one `type:"index"` page and pick the
mechanism that matches the difference:

- **Preset / hardcoded filter, default filter, or column order** — one page,
  reached from each former menu entry via `menu[].query` (documented on the
  manifest v2 schema as "deep-links a nav entry to a pre-filtered index
  page"). The filter moves from a second page definition to a query parameter
  on the link.
- **Scoped filter** (the caller's own rows, the caller's team's rows) — one
  page, with an `authorization` block `match` clause, which OpenRegister's
  `PermissionHandler` already evaluates at read time. This is the fix for the
  role-per-page pattern hrmq shipped: once the schema scopes rows to the
  caller, "my timesheets" and "timesheets" are the same page seen by
  different people.
- Delete the now-redundant `pages[]` entries and any menu/menu-layout entries
  that pointed only at them; repoint their menu items at the surviving page
  (with `menu[].query` where a preset was needed).

Re-run `./scripts/run-hydra-gates.sh --scope-to-diff` and confirm gate 68
reports a non-growing `findings=` count.

## See also

- ADR-097 — navigation budget; Decision 5 is the rule this gate enforces,
  Decision 8 is the enforcement design (`gate-52`-style ratchet) the wider
  `navigation-budget` gate follows, adapted here for the duplicate-index
  measure specifically
- ADR-020 — gate scope to PR diff / ratchet-vs-base-ref pattern
- ADR-037 / ADR-044 — the `manifest.d` fragment pipeline and
  `menu-layout.json` relocations this gate reads via the effective manifest
- `.claude/skills/hydra-gate-custom-widget-ratchet/SKILL.md` — the ratchet
  model this gate follows
- `.claude/skills/hydra-gate-effective-manifest-crossref/SKILL.md` — the
  effective-manifest assembly this gate reuses
