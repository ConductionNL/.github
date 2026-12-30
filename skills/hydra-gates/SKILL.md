---
name: hydra-gates
description: Run the Hydra mechanical quality gates — mechanical checks spanning security (auth/IDOR, CSRF, secrets), accessibility (WCAG 2.2 AA), manifest/spec-coverage, licensing, and dependency-config conformance (see this skill's gate table for the full enumeration; the list is intentionally not restated here since it goes stale) — via the shared script and summarise the failures. Invoked by the builder's Rule 0b wrapper (mechanically, on every iteration) and by the reviewer / security reviewer's mandatory first step. Single source of truth is the public composer package conduction/hydra-gates (ConductionNL/.github, hydra-gates/); scripts/run-hydra-gates.sh here is a delegator. The authoritative gate inventory is read from the runner at run time and printed as a COVERAGE line.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, all-gates]
---

## Purpose

One entrypoint for the Hydra mechanical gates. Run this first, **before** reading files for architectural review or broader work.

## How it works

> ## Where the gates live — read this first
>
> **The gate bash is no longer in this repository.** It is the public composer
> package **`conduction/hydra-gates`**, hosted in **`ConductionNL/.github`**
> under **`hydra-gates/`**. hydra **delegates** to it and keeps no copy — two
> copies that drift is the failure the gates exist to catch.
>
> hydra is private, so a composer `vcs` repository pointed at it would need
> credentials in every consuming repo and every CI runner. That is what blocked
> the openbuild pilot with `Source path "../hydra" is not found`.
>
> `scripts/run-hydra-gates.sh` is now a **delegator** with an unchanged calling
> contract — same flags, same output, same exit codes — so every caller below
> keeps working unmodified. It resolves the package via `$HYDRA_GATES_HOME` →
> `/usr/local/lib/hydra-gates/hydra-gates` (container) →
> `vendor/conduction/hydra-gates/hydra-gates` → sibling `../.github/hydra-gates`,
> and **exits 99 rather than degrading into a pass** if it finds none.
>
> **Do not restate the gate count anywhere in this file.** The inventory is read
> out of the runner at run time and printed as a COVERAGE line. A number written
> down here is exactly how a declared total went on disagreeing with the number
> of gates actually reporting — two of them were skipping silently — and the
> total has moved several times since.
>
> **Where the `scripts/…` paths in the per-gate skills point.** Every
> `hydra-gate-*` skill describes its implementation with a path like
> `scripts/lib/check_<gate>.py`. Those paths are relative to the **package
> root**, not to hydra — the helpers moved with the gates and no longer exist in
> this repository. Read them as
> `vendor/conduction/hydra-gates/hydra-gates/scripts/…`, or wherever
> `resolve_hydra_gates` located the package for your run.

**`scripts/run-hydra-gates.sh`** is invoked from three places:

1. **Builder wrapper** (`images/builder/entrypoint.sh` Rule 0b loop) — runs the script mechanically between Claude turns. Exit code drives focused fix passes; build can't reach push with any gate red.
2. **Reviewer / security reviewer containers** — invoke the script from this skill as the mandatory first step.
3. **Local / manual** — `./scripts/run-hydra-gates.sh [app-dir]` from any repo root.

The script emits `[gate-N] <name>: PASS | FAIL[<reasons>]` lines and returns exit code = number of failing gates. Detail logs land at `/tmp/hydra-gate-<name>.log` per-gate.

## The gates

> This table is a **navigation aid, not the inventory.** The authoritative set
> lives in the package, and the run prints how many of it actually reported.
> If this table and a run disagree, the run is right.

| # | Gate | What it catches | Per-gate skill |
|---|---|---|---|
| 1 | **SPDX headers** | every `lib/**.php` has `@license` + `@copyright` PHPDoc | `hydra-gate-spdx` |
| 2 | **Forbidden patterns** | no `var_dump`/`die`/`error_log`/`print_r`/`dd`/`dump` in `lib/` | `hydra-gate-forbidden-patterns` |
| 3 | **Stub scan** | no "In a complete implementation", no empty BackgroundJob `run()`, no Vue hard-coded fetch stubs | `hydra-gate-stub-scan` |
| 4 | **Composer audit** | no known CVEs in composer.lock | `hydra-gate-composer-audit` |
| 5 | **Route-auth** | every controller method in `appinfo/routes.php` declares its NC auth posture via attribute/tag | `hydra-gate-route-auth` |
| 6 | **Orphan-auth** | `is*`/`requires*`/`validate*`/`authorize*`/`check*`/`ensure*`/`verify*`/`assert*` methods have at least one external caller | `hydra-gate-orphan-auth` |
| 7 | **No-admin-IDOR** | every `#[NoAdminRequired]` method has an in-body guard (OCSForbiddenException / isAdmin / authorize*/require*/ensure*) | `hydra-gate-no-admin-idor` |
| 8 | **Unsafe-auth-resolver** | no `catch(\Throwable){return null;}` in auth/permission/role resolver methods (CWE-863 fail-open) | `hydra-gate-unsafe-auth-resolver` |
| 9 | **Semantic-auth** | auth annotation matches method body: `#[NoAdminRequired]` must not coexist with `requireAdmin()` body; `#[PublicPage]` must not coexist with in-body auth checks | `hydra-gate-semantic-auth` |
| 10 | **Initial-state** | no `getElementById(...).dataset.*` reads in `.vue`/`.js`/`.ts` — server data must use `IInitialState` + `loadState()` | `hydra-gate-initial-state` |
| 11 | **Admin-router** | admin settings Vue components must NOT appear in `src/router/` — they're rendered by NC's settings framework, never as frontend routes | `hydra-gate-admin-router` |
| 12 | **NC-input-labels** | every `<NcSelect>` has `inputLabel` or `ariaLabelCombobox` (manual `<label>` breaks a11y wiring) | `hydra-gate-nc-input-labels` |
| 13 | **Modal-isolation** | `<NcModal>` / `<NcDialog>` markup lives in `src/modals/` or `src/dialogs/`, not inline in parent components | `hydra-gate-modal-isolation` |
| 14 | **Route reachability** | every Controller method returning a Response is reachable from `appinfo/routes.php` (no dead endpoints) | `hydra-gate-route-reachability` |
| 15 | **Dashboard-antipattern** | a `type:"dashboard"` page must not be a single full-grid custom widget (dashboard-in-widget nesting) | `hydra-gate-dashboard-antipattern` |
| 16 | **Spec-coverage** | every changed backend (public/protected) + frontend method carries `@spec openspec/...` or a reason-bearing `@spec exclude <reason>` (ADR-003 traceability, diff-scoped per ADR-020) | `hydra-gate-spec-coverage` |
| 17 | **Redundant-controller** | per-schema CRUD controllers/services that just wrap OpenRegister `ObjectService::find/createFromArray/updateFromArray/deleteFromId` — dead code per ADR-022 because the frontend goes through `useObjectStore` → openregister directly | `hydra-gate-redundant-controller` |
| 18 | **Notification-dialect** | HARD-FAIL on the legacy `x-openregister-notifications` dialect (singular `channel`/`recipient`, `lifecycleEnter`/`trigger.calculated`, `idempotencyKey`, `alsoDispatchLifecycle`, `@self.`) in `lib/Settings/*register*.json` — block-scoped JSON parse, not whole-file grep; WARNS (non-blocking) on imperative `*NotificationService` / `implements INotifier` / `createNotification()+notify()` dispatch in a leaf app (engine app skipped). ADR-031 canonical dialect | `hydra-gate-notification-dialect` |
| 19 | **E2e-coverage** | every changed openspec scenario is referenced by at least one Playwright `@e2e` annotation or carries a reason-bearing `@e2e exclude <reason>` | `hydra-gate-e2e-coverage` |
| 20 | **OR ObjectService API** | no calls to fabricated OR ObjectService methods (`findObjects(` / `findObject(` / `createFromArray(` / `deleteFromId(`) — real surface is `find` / `findAll` / `saveObject` / `createObject` / `updateObject` / `deleteObject` | (inline in `run-hydra-gates.sh`) |
| 21 | **Conflict-markers** | no un-resolved `<<<<<<< / ======= / >>>>>>>` markers in tracked PHP/JS/TS/Vue/JSON/MD source | (inline in `run-hydra-gates.sh`) |
| 22 | **Manifest-validation** | every `src/manifest.json` validates against the canonical @conduction/nextcloud-vue schema | `hydra-gate-manifest-validation` |
| 23 | **OR-abstraction-anti-patterns** | per ADR-022, apps must not re-grow approval chains, audit-trail listeners, tenant middleware, RBAC services, workflow engines, or hit shared-PDOK directly | (shared `lint-or-abstraction-anti-patterns.sh`) |
| 24 | **Integration-parity** | every registered nextcloud-vue integration declares BOTH a sidebar `tab` AND a `widget` component (ADR-019) | (thin wrapper in `scripts/check-integration-parity.sh`) |
| 25 | **Contract-coverage** | every newly-ADDED public controller method registered in `appinfo/routes.php` has a Newman/Postman contract assertion or PHPUnit controller test, or carries `@contract exclude <reason>` | `hydra-gate-contract-coverage` |
| 26 | **Visual-coverage** | every newly-ADDED Vue page/view component has a tests/e2e/visual baseline or e2e workflow, or carries `@visual exclude <reason>` | `hydra-gate-visual-coverage` |
| 27 | **No-phantom-cross-app-rpc** | forbid the phantom cross-app *RPC* patterns ADR-041 bans (`getLeaf`, registry RPC with quoted appId, fictional `IntegrationService`, sibling-app HTTP without session-forwarding) | `hydra-gate-no-phantom-cross-app-rpc` |
| 28 | **License-triangle** | per-file `@license` PHPDoc values in `lib/**.php` agree with `composer.json`'s `license` field — catches drift gate-1 misses | `hydra-gate-license-triangle` |
| 29 | **Gitignore-then-commit** | new `.gitignore` entry + tracked files at that path = `git rm --cached` oversight (diff-scope only) | `hydra-gate-gitignore-then-commit` |
| 30 | **Public-monitoring** | controllers with monitoring-shaped route names (`metrics`/`health`/`liveness`/`readiness`/`probe`) carry `#[PublicPage]` — gate-5 only checks SOME annotation is present | `hydra-gate-public-monitoring` |
| 31 | **Img-alt** | every `<img>` in `.vue` templates declares `alt` / `:alt` / `v-bind:alt` / `alt-text` (WCAG 2.2 AA SC 1.1.1) | `hydra-gate-img-alt` |
| 32 | **Semantic-controls** | non-semantic elements with `@click` declare `role` + `tabindex` + key handler — or use `<NcButton>` / `<button>` / `<a href>` (WCAG 2.2 AA SC 2.1.1, 4.1.2) | `hydra-gate-semantic-controls` |
| 33 | **Axe-core** | consumes `tests/axe/report.json` from the browser-tests step; fails on any serious/critical violation (WCAG 2.2 AA: contrast 1.4.3 / 1.4.11, landmarks 1.3.1, ARIA 4.1.2, live regions 4.1.3, target size 2.5.8). SKIPS if the report file is absent (opt-in until wired up). | `hydra-gate-axe` |
| 34 | **Window-confirm** | no `window.confirm(` / `window.alert(` / `window.prompt(` in `.vue` / `.js` / `.ts` — ADR-004 hard rule, use `NcDialog` / `CnFormDialog` (WCAG 2.2 SC 4.1.2, 3.3.4) | `hydra-gate-window-confirm` |
| 35 | **Img-alt-empty-only** | escalates gate 31 — `<img alt="">` paired with a `:src` whose bound expression names a content-image noun (`avatar`, `photo`, `thumbnail`, `picture`, `headshot`, `portrait`, `profilePicture`) is the "I made gate 31 green by lying" anti-pattern (WCAG 2.2 SC 1.1.1) | `hydra-gate-img-alt-empty-only` |
| 36 | **Tabindex-positive** | flag any `tabindex="N"` with N ≥ 1; only `"0"` (natural order) and `"-1"` (programmatic focus only) are allowed (WCAG 2.2 SC 2.4.3) | `hydra-gate-tabindex-positive` |
| 37 | **Aria-hidden-focusable** | flag elements with `aria-hidden="true"` that are also focusable (native focusable tag / `tabindex` / interactive `role`) — keyboard users land on a "blank" focus (WCAG 2.2 SC 4.1.2) | `hydra-gate-aria-hidden-focusable` |
| 38 | **Skip-link** | every entry-point Vue (`App.vue`, `*Root.vue`) and admin/settings PHP template provides a skip-to-content affordance — via `<NcContent>` shell inheritance OR an explicit `<a class="skip-link" href="#main">` (WCAG 2.2 SC 2.4.1) | `hydra-gate-skip-link` |
| 39 | **Button-name** | `<NcButton>` / `<button>` with no text content AND no `aria-label` / `aria-labelledby` / `title` is invisible to screen readers — icon-only buttons must declare a name (WCAG 2.2 SC 4.1.2) | `hydra-gate-button-name` |
| 40 | **Form-label-association** | generalises gate 12 to all input shapes: `<input>`, `<textarea>`, `<NcTextField>`, `<NcCheckboxRadioSwitch>`, `<NcRichContenteditable>`, `<NcInputField>` (WCAG 2.2 SC 1.3.1, 3.3.2) | `hydra-gate-form-label-association` |
| 41 | **Html-lang** | `<html>` tags in `appinfo/templates/` and `templates/*.php` carry a `lang=` attribute (WCAG 2.2 SC 3.1.1) | `hydra-gate-html-lang` |
| 42 | **Link-text-quality** | flag `<a>` / `<router-link>` with non-descriptive text — "Click here", "Read more", empty bodies; `aria-label` and Vue interpolations are accepted escape hatches (WCAG 2.2 SC 2.4.4) | `hydra-gate-link-text-quality` |
| 43 | **Table-headers** | every `<table>` has at least one `<th scope="col\|row">` — and detect `<table>`s with only `<td>` (layout-table anti-pattern) (WCAG 2.2 SC 1.3.1) | `hydra-gate-table-headers` |
| 44 | **Autocomplete-attr** | `<input>` with a semantic name/id (`email`, `tel`, `address`, `password`, `username`, …) must declare `autocomplete=` (WCAG 2.2 SC 1.3.5) | `hydra-gate-autocomplete-attr` |
| 45 | **Prefers-reduced-motion** | every `<style>` with `transition:` / `animation:` must also contain `@media (prefers-reduced-motion: reduce)` (WCAG 2.2 SC 2.3.3 — AAA but routine Dutch audit checkpoint) | `hydra-gate-prefers-reduced-motion` |
| 46 | **Spec-anchor-existence** | every `@spec openspec/...` tag in a changed file resolves to an existing file and anchor | — |
| 47 | **Security-change-has-tests** | a PR touching security-sensitive code (auth annotations, CSRF, session, URL parsing, permission checks) must also touch tests | — |
| 48 | **CSRF-cochange** | removing `@NoCSRFRequired` / `#[NoCSRFRequired]` from a controller method must be accompanied by the matching frontend/test change | — |
| 49 | **Controller-exception-translation** | a controller calling a service that documents `@throws DoesNotExistException` must translate it to a response, not leak a 500 | — |
| 50 | **Security-config-fail-mode** | a security-relevant config key read via `getValueString(...)` must fail CLOSED, not default to permissive | — |
| 51 | **Schema-property-titles** | every property of every schema in a changed OpenRegister register carries a human-friendly English `title` | — |
| 52 | **Custom-widget-ratchet** | govern the growth of custom `kind:"widget"` component-registry entries (ADR-036 five-kind registry) | — |
| 53 | **Effective-manifest-crossref** | build the EFFECTIVE manifest exactly as the lib bootstrap does (`src/manifest.json` + `src/manifest.d/*.json`) and cross-check its references | — |
| 54 | **Relation-dialect** | enforce the ONE canonical OpenRegister relation dialect (ADR-062 rules 6/7/10) across changed register files | — |
| 55 | **Detail-page-discipline** | the manifest side of the ADR-062 detail-page grid discipline (rules 1/2/5/8/9) on changed manifests | — |
| 56 | **Register-handler-resolution** | every class/FQCN + method referenced from an OpenRegister register JSON actually exists | — |
| 57 | **Orphaned-write-capability** | every PUBLIC side-effecting method on `lib/Service/**` (`post`/`create`/`save`/`emit`/`dispatch`/`notify`/…) has a caller | — |
| 58 | **E2E-networkidle** | `networkidle` NEVER settles on Nextcloud — NC's notification poll keeps a request in flight for the whole run | — |
| 59 | **Unclosable-gate** | a version/state config key that is READ but never WRITTEN is not a gate — it sits at its default forever and the comparison never changes | — |
| 60 | **Icon-vocabulary** | every manifest menu `icon` comes from the canonical semantic icon vocabulary (ADR-077) | — |
| 61 | **Listener-work-placement** | a listener on a POST object event (`ObjectCreatedEvent`/`ObjectUpdatedEvent`/`ObjectDeletedEvent`) doing outbound I/O, a write, or an unbounded `findAll()` synchronously, with neither `ListenerDeferralService` deferral nor a reason-bearing `@listener-placement inline <category> — <reason>` (ADR-078) | `hydra-gate-listener-work-placement` |
| 93 | **Composer-cooldown-config** | every app's `.github/dependabot.yml` declares a `composer` package-ecosystem entry with `cooldown.default-days >= 2` and `exclude: ["conduction/*"]` (ADR-093, proposed) — full-tree, mandatory once `composer.json` exists, mirroring gate 84's posture | `hydra-gate-composer-cooldown` |
| 116 | **Connections-declaration** | `lib/Settings/connections.json` validates against integriq's vendored schema, `app` equals the info.xml id, connection keys are unique, and every `#section-<name>` settings anchor is defined under `src/` or `templates/` (hydra#668). Delta gate, warning only; `HYDRA_GATE_CONNECTIONS_DECLARATION_BLOCKING=1` makes it block per repo | `hydra-gate-connections-declaration` |
| 126 | **PR-size** | a PR changes at most 1,000 hand-written lines (additions plus deletions); lock files, generated files, quality baselines, snapshots and build output (`lib/pr-size-exclusions.txt`, shared with `promo-cut.py`) are not counted. Promotion snapshots and PRs opened before 2026-12-30T20:00Z pass with an info line | — |

A11y SCs covered by the gate set are mapped one-to-one in [openspec/architecture/wcag-coverage.md](../../openspec/architecture/wcag-coverage.md). All a11y gates (12 + 31-45) together hit ~18 of the 49 in-scope WCAG 2.2 AA SCs statically — comfortably past the industry ~30% automation ceiling and approaching the ~40% ceiling once axe-core's runtime contribution is layered in.

## How to invoke

In a container (builder / reviewer / security):
```bash
/usr/local/lib/hydra/run-hydra-gates.sh --scope-to-diff
```

On a local checkout:
```bash
./scripts/run-hydra-gates.sh [--scope-to-diff [--base BRANCH]] [path-to-app-dir]
```

**ADR-020 — `--scope-to-diff` is the default pipeline mode.** The flag restricts every gate to files added/modified (`--diff-filter=ACMR`) in the current branch vs the base (default `origin/development`). All 4 pipeline positions (builder Rule 0b, code-reviewer pre/post-flight, security-reviewer pre/post-flight) now pass this flag. Override base via `--base main` or the `HYDRA_GATE_BASE_REF` env var. Without the flag, gates revert to full-repo scan — use that for `ready-for-audit` baseline sweeps, never for PR gating.

The per-gate skills (`hydra-gate-spdx`, `hydra-gate-no-admin-idor`, etc.) describe the fix for each failure class — consult them when the summary line points at a specific gate.

## Key guarantees

- **One implementation, three call sites.** Builder wrapper + both reviewer containers + manual runs all go through `scripts/run-hydra-gates.sh`, which delegates to the `conduction/hydra-gates` package. A gate edit happens once, in the package — hydra holds no second copy to keep in step.
- **Coverage is asserted, not assumed.** The package states how many of its declared gates actually reported, and names the ones that did not. A gate whose prerequisite is missing checks NOTHING and is never counted toward a green — which is why no count is written down in this file.
- **Mechanical in the builder.** The Rule 0b wrapper runs the script between Claude turns — not via the skill system. Claude cannot skip a gate.
- **Skill-invoked in reviewers.** Reviewer/security CLAUDE.md tell Claude to run `/usr/local/lib/hydra/run-hydra-gates.sh` and fix every FAIL before anything else. Future work: move to wrapper enforcement in those containers too.
- **Exit code contract.** Zero = all green. Any non-zero = number of failing gates.

## Sample output

Sample runner output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when every gate is green
- [examples/fail.log](examples/fail.log) — what stdout looks like when several gates fail; each FAIL line points at `/tmp/hydra-gate-<name>.log` for per-finding detail, and exit code = number of failing gates. Consult the per-gate skill (e.g. `hydra-gate-spdx`) for the deterministic Fix action.
