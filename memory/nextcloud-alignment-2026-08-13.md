---
name: nextcloud-alignment-2026-08-13
description: "Nextcloud CI/CD alignment — 2026-08-12/13"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
# Nextcloud CI/CD alignment — 2026-08-12/13

Operational plan and full numbers: **`/home/rubenlinde/fleet-board/PLAN-nextcloud-alignment.md`**.
This file holds the lessons; the plan holds the state.

## What shipped

All 18 core apps: `conduction/coding-standard`, centralised phpcs + phpmd + phpstan,
`nextcloud-test-refs` covering the declared range, `.prettierrc` gone, nc-vue
`2.2.0-vue3.16`, `conduction/hydra-gates` v1.7.3. gate-65 grew rules for the matrix,
phpmd, phpstan, prettier and the `stylelint:fix` glob.

## 🔴 The gate scripts do NOT come from composer.lock

The shared workflow checks out `ConductionNL/.github` at `hydra-gates-ref` (default
`main`) and runs the gates from there. So **a gate fix reaches every app on its next
run, with no tag and no bump**. The `conduction/hydra-gates` *package* version only
governs `quality-config/*` (phpcs, phpmd, phpstan-base) — those DO need a release.
Four of five apps pinned no `hydra-gates` in `development` at all, so a
"lock-pinned" comparison would have compared v1.7.0 against nothing.

## 🔴 ADR-020 superseded mid-programme

`.github@main` `4c37371d`, 2026-08-12 13:14Z: gates scan the **whole tree by default**,
even on a real `pull_request`. Consequences:

- a one-file PR inherits the app's entire backlog (~3,900 findings fleet-wide, as the
  ADR predicted)
- **never attribute by comparing a post-13:14Z PR run to a pre-13:14Z base run** — they
  were measured by different rules
- a green from before that commit may have measured nothing

**How to attribute now:** run the gate package from `.github@main` against BOTH trees
(PR side at the merge-base, base side at `development~1`) and compare failure SETS.

🔑 The control that makes a "no difference" result believable: **gate-65 fails on every
base and passes on every PR.** Without a known difference the comparison could be
reporting "same" whatever it is fed.

## 🔴 Three gates misread reformatted code in one day

gate-48 (#388), gate-14 (#391), **gate-16 (#399 — 1071 false findings → 0)**.
`git diff -w` does **not** fix this class: a brace that moves onto the signature line is
a **token that changed lines**, not whitespace that changed width.

gate-16's fix normalises brace placement, indentation, PHP trailing commas, equivalent
quote spellings and statement re-wraps, **intersected** with git's own added-line set so
it can only narrow scope. Deliberately NOT normalised: string-literal content,
interpolating/escaped literals, JS commas and re-wraps (elision/ASI), re-wraps across a
`//` (inserting a break there *uncomments* code), `string|null` → `?string`.

## 🔴 Fixing the obvious cause would have made it worse

gate-24 SKIPPED because nc-vue vue3.9 ships no `scripts/` (first at vue3.14). But
bumping the dependency alone would have made gate-24 report **PASS having correlated
nothing**: openregister's leaves are `IntegrationProvider` classes, not
`new LeafDescriptor(`, so `descriptors.length === 0` → `reportCrossRef` **returned
silently on `!ran`**, and that half is WARN-only.

Fixed in nc-vue #635 (published `2.2.0-vue3.16`): recognise `IntegrationProvider`, match
**both** `registerIntegration(` and `integrations.register(`, and be **loud** when it
correlates nothing. It then found 4 real openregister defects (`openregister#2454`).

🔑 **The honest SKIP was worth more than the green.** And `renderMode` is recorded as
`null` for provider faces rather than defaulted — defaulting would have *invented*
mismatches against JS that legitimately says `'mount'`.

⚠️ gate-24 runs a **repo-local** `scripts/check-integration-parity.sh`; only some apps
have one, and procest/hermiq deliberately vendor their own checker. So the npm package
shipping `scripts/` only changes openregister.

## 🔴 A conditional path in a shared config

`phpstan-base.neon` declared `vendor-bin` and `lib/Resources/template`. **No spelling is
safe on both PHPStan majors:**

| spelling | 1.12.x | 2.2.x |
|---|---|---|
| plain | accepted silently | **ABORTS** — validates entries; 0 files analysed |
| `(?)` | fine | **ABORTS** — NEON reads `… (?)` after `%…%` as an **entity** |
| `'…(?)'` | **marker NOT stripped** → matches nothing | fine |

The quoted form is the dangerous one: silent where the directory is absent, breaking
where it exists (openbuild ships 31 files there). v1.7.3 removes them from the base; the
four apps that have the directory carry it themselves.

⚠️ **I merged v1.7.2 and cut the tag before running it.**
🔑🔥 **`[OK] No errors` is also exactly what a zero-file run prints — count the files.**

## Other measured traps

- **Moving a ruleset into `vendor/` disarms the PHPMD baseline.**
  `Baseline\BaselineFileFinder::find()` looks beside the **first ruleset argument**.
  Same bytes, new location: opencatalogi **0 → 6 findings, exit 0 → 2**.
- **`RuleSet::addRule()` APPENDS.** zaakafhandelapp's "inert duplicate" rules kept the
  strict copy live alongside the loose one, so its #201 relaxation had never taken
  effect. Recorded as harmless; it was the opposite.
- **`--ignore-platform-reqs` also discards `config.platform.php`** →
  [[ignore-platform-reqs-discards-config-platform]]. Use targeted
  `--ignore-platform-req=ext-xsl` instead. For ssh VCS deps:
  `git config --global url."https://github.com/".insteadOf "git@github.com:"`.
- **Nextcloud DOES publish `@nextcloud/prettier-config`** and `nextcloud/forms` uses it
  (with `eslint-config-prettier`); 9 of 10 flagship apps do not. I wrote "Nextcloud uses
  no prettier" into 8 merged PRs after checking two repos. The deletion still holds:
  NC's config is `useTabs: true, singleQuote: true` and the fleet's was **2-space +
  double quotes**, wired to nothing.
- **"4 apps have zero `vue/no-deprecated-*` rules" was wrong for launchpad** — it
  declares 18 of them inline. Absence of the `conductionVue3Fixes` import was used as a
  proxy for absence of the rules; it is not one.

## Method notes worth keeping

- **Assert the outcome, not the absence of noise.** I checked "the lock diff has no
  stray lines"; it passed on an **empty** diff because composer had failed silently, and
  three apps merged unbumped.
- **Print the edit before the result.** A `PermissionError` on a root-owned vendor file
  meant my edit never applied, so a "the quoted form passes" run had tested the
  unmodified file.
- **`gh` is a confined snap — it cannot read `/tmp`.** Keep `--body-file` under `$HOME`.
- Merging a branch across a wholesale reformat: take `development`'s bytes for every
  conflicted file, then re-run the app's own formatter. On shillinq the formatter then
  reported **exactly 134 of 1293 files needing fixes — precisely the resolved set**,
  which a wrong-direction resolution cannot produce.

## 🔴 Two of three layers were tabs; the third was enforced by NOTHING

Asked "if nextcloud uses tabs so should we". Measuring it found a real gap:

| layer | enforcement |
|---|---|
| PHP | php-cs-fixer via `nextcloud/coding-standard`, `setIndent("\t")` ✅ |
| JS/Vue | `@nextcloud/eslint-config`, `indent: ['error','tab']` ✅ |
| **CSS/SCSS** | **NOTHING** — `@nextcloud/stylelint-config@3.2.2` has no indentation rule; **stylelint 15+ dropped stylistic rules** ❌ |

Result: openregister mixed **391 tab-lines with 511 space-lines**; opencatalogi's CSS was
**100% spaces** — both against an `.editorconfig` saying `indent_style = tab`.

`prettier` + `@nextcloud/prettier-config` (`useTabs: true`) is what Nextcloud uses and the
only tool covering CSS/SCSS. Pilot larpingapp#321: styles → **86 tab / 0 space**.

🔴 **`require('eslint-config-prettier')` must be LAST in `eslint.config.js`** — without it
the pilot had **29 eslint errors**, all formatting rules fighting prettier (the
php-cs-fixer/PHPCS jurisdiction trap). It turns rules OFF only: all 21
`vue/no-deprecated-*` stayed ON.

🔴 **Glob code+styles, never `.`** — unrestricted prettier rewrote **165 markdown and 81
JSON** files including `openspec/**` (**gate-16 parses `@spec` anchors, gate-19 parses
Scenario headings** there), `l10n/*.json` and `lib/Settings/**.json`. A formatter fighting
a gate over one file is how the gate loses quietly.

⚠️ **Assert the RESOLVED prettier config before formatting** — with no config it silently
uses defaults and writes double quotes, which NC's config forbids. I hit this after a
`git checkout -- .` reverted the `prettier` key out of `package.json`.

## 🔴 The absence-reads-as-success trap, three times in one afternoon

1. An agent reported two checks "no longer red". They were red — they **had not been
   created yet**. It printed `total=35` where the previous head had 37 and read the two
   missing names' absence from the non-success list as success. It caught itself.
2. I then read a run's failure list as empty — the run was **`in_progress`**. Status
   field, not failure list, is the discriminator.
3. Earlier the same day: a `stray-lines` check that passed on an **empty** diff.

🔑 In all three the disconfirming number was already on screen. **Compare the count to
what it should be, not the list to what you hoped.**

## Corrections to my own claims this session

- **"CSS/SCSS is enforced by nothing."** Wrong: I measured
  `@nextcloud/stylelint-config@3.2.2` (latest published) while the fleet pins **`^2.4.0`**,
  which DOES ship `indentation: 'tab'`. ⚠️ **npm-pack the version the consumer resolves,
  not the newest.** The real defect was better: **10 of the 11 apps with a `css/` dir
  exclude it from the stylelint glob** — openregister's 511 space-lines all live in
  `css/main.css`, outside `src/**`. A coverage gap, not a rule gap.
- **"The Vue handler conversions broke openregister's Newman."** Inference, not
  measurement. Newman **never runs** — the job dies in an earlier PHPUnit step — and the
  failure set is byte-identical on `development`.

## Prettier ↔ Vue ↔ eslint, measured

- 🔴 **`semi: false` breaks Vue inline handlers.** Vue treats a handler as raw statements
  only when it contains `;`; prettier strips it and `@vue/compiler-sfc` fails with
  `Unexpected token, expected ","`. **80 handlers across 3 apps**; it broke pipelinq's and
  openregister's builds. Fix by extracting to a method or `() => { … }`.
- 🔴 **`eslint-config-prettier` must be LAST** — without it, 29–625 eslint errors per app,
  all formatting rules fighting the formatter. It turns rules OFF only; all 21
  `vue/no-deprecated-*` survive. It does **not** cover `lines-between-class-members`.
- **Prettier 3 reads `.gitignore` by default** — so most of an ignore list is
  belt-and-braces; the load-bearing entries are the **non**-gitignored ones (`l10n/*.js`,
  a tracked vendored `phpmetrics/`).
- ⚠️ **`gh pr view --json files` caps at 100 files** — any diff-scope claim on a large PR
  must paginate the API. It silently truncated a verification.
- ⚠️ **A stale merge base can make a PR red while `development` is green** — CI tests
  `merge <pr> into <base-at-branch-time>`. openconnector's phpstan failed against a base
  commit whose `@return` the *next* commit fixed. Merge `development` in before blaming
  the PR.
- ⚠️ **A test can be too formatting-sensitive.** nldesign's PHPUnit asserted on CSS *line
  layout*; prettier's argument-per-line wrapping broke it. Fix the assertion, not the
  format — and prove the relaxed regex can still fail.

