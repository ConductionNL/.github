---
name: fleet-cicd-truthfulness-programme
description: "The 2026-08-05/06 overnight programme that made the 16-app Nextcloud fleet's CI truthful — final state, what remains, and the decisions waiting for Ruben"
metadata:
  node_type: memory
  type: project
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-07T12:20:57.041Z
  hub: hub_programmes
  visibility: public
---

## Status 2026-08-06 ~13:00 — HALTED on the Anthropic monthly spend limit

Background agents can no longer start (`You've hit your monthly spend limit`). Everything below is
measured, not estimated. Raise the limit at claude.ai/settings/usage to resume.

## Final measured state — `development`, all 16 apps

**Fully green (0 failures): `openregister`, `opencatalogi`, `procest`.**

Everything else is 2–4 failures. ⚠️ **`Quality Report` appears in every one of them and is a PURE
AGGREGATOR** of the other jobs — never count it as independent debt.

| category | repos |
|---|---|
| Hydra Gates | openconnector · pipelinq · shillinq · scholiq · nldesign · softwarecatalog · launchpad · portaliq |
| Newman | docudesk · shillinq · decidesk · larpingapp |
| E2E | decidesk · openbuild · nldesign |
| Frontend Check | larpingapp (`test:l10n`) · portaliq (`check:manifest`) |
| other | openconnector PHPUnit 8.3/stable31 · pipelinq phpstan + stylelint · doriath phpmd |

⚠️🔥 **A Hydra Gates green on a mainline push scopes ~1 FILE** (`github.event.before`..HEAD).
The honest full-tree measurement is the **`development → beta` sync PR** (base `origin/beta`,
146–3118 files). Measured that way: **procest 25 failing gates / 640 findings**, **openregister ≥18
/ ≥594**. **True fleet scale ≈ 3,900 findings** — gate-16 spec-coverage 924, gate-19 e2e 706,
gate-46 331, gate-40 174, gate-58 143. **gate-19 alone is ~700 honest Playwright tests.**

### 2026-08-07 — openconnector `development`, measured against `origin/beta`

**20 failing gates → 8**, verified on the real CI run after merging #1169 and #1175.

Cleared: 9 semantic-auth · 14 route-reachability · 17 redundant-controller · 30 public-monitoring ·
32 semantic-controls · 38 skip-link · 40 form-label-association · 43 table-headers ·
45 prefers-reduced-motion · 54 relation-dialect · 55 detail-page-discipline · 58 e2e-networkidle
(+60 icon-vocabulary, which my own gate-55 fix broke and the same run caught).

⚠️ **Half of those were GATE defects, not app defects** — fixed in `.github` #198/#199/#201/#202
rather than by weakening the apps. See
[[stale-checkout-made-me-fix-a-gate-ci-never-runs]] and
[[gate-9-admin-rule-never-matched-a-real-guard]]. gate-30 and gate-38 in particular could
ONLY be closed app-side by a security regression (publishing metrics anonymously) or by a second
redundant skip link.

**Round 2 (#1178, #1181) then cleared gate-46, gate-49 and gate-51 as well** — 20 → **5**.
More gate defects found doing it, all fixed in `.github`:
- **#206 gate-46** — a fragment copied from a real GitHub link was slugified again before comparison,
  so `call_logsessionid` became `call-logsessionid` and matched neither alias.
- **#207 gate-51** — an ADR-037 overlay fragment (`{"writeOnly": true}`) was asked for a title the
  BASE register owns. 25 → 16 findings, all 9 removed pure overlays.
- **#208 gate-19** — `\b` matched the `test` in `rx.test(text)`, so a console-filter helper made the
  gate report all 11 dead-letter refs as "referenced only by a test that never runs".
- ⚠️🔥🔥🔥 **#209 gate-19 — the finding count was RETURNED AS AN EXIT STATUS.** A byte holds 255:
  266 findings exited as **10**, and **256 findings would have exited 0 = PASS**. openconnector's
  real gate-19 number was **266**, not the 21 every earlier run reported.

🔑 openconnector also needed a spec it had never written: 22 `@spec` tags pointed at hydra's
company-wide `adr-023-action-authorization.md`, which does not exist in the leaf repo. Wrote
`openspec/specs/action-authorization/spec.md` (the app's ADOPTION) and retargeted per subject.

**Still red on openconnector:** gate-16 (108 methods missing `@spec`) · **gate-19 (265 scenarios —
the honest number)** · gate-25 (16 endpoints) · gate-26 (13 components) · gate-57 (1 — see below).

⚠️ **PHPUnit stable32 still fails and it is NOT the tests** — 2108 pass. The coverage ratchet cannot
measure its merge base `01a15d4f` (tip of `beta`, an old release-merge commit). Clears only when
`development → beta` is released, which is the human gate. 🔑 the ratchet's base ≠
`git merge-base development beta` (071eb50e) — worth a look if it ever matters.

🔑 gate-57's 2 findings are genuine: **LTI Tool-role outbound is implemented, spec'd, unit-tested and
unreachable** — no route, job or flow step calls `LtiAgsService::publishScore()`. Filed
openconnector#1176; needs a design decision, not a cleanup.

## What was actually fixed

- **npm**: whole fleet was pinned to an **unpublished** `@conduction/nextcloud-vue` line, green only
  from the Actions cache. All 22 repos + petstore's `main` repointed to a live version.
- **Gates**: `hydra-gates` v1.5.0/v1.5.1 cut and **all 16 unpinned** (contract is now `@main`).
  gate-46 2,228→918, gate-40 1,211→517, gate-9 45→11, each mutation-checked BOTH ways.
- **Coverage ratchet**: the old guard **exits 0 on a real 1.44% regression**. Replaced with a
  merge-base comparison (`.github#181` + 16/16 app PRs).
- **Concurrency**: 12 of 16 repos had every mainline push run cancelled ~9s in, so push-only jobs had
  never produced a verdict.
- **E2E now genuinely runs** in scholiq (404/2), shillinq (202→246 passing, 53→20 failing),
  openbuild (169/4), decidesk (56→94 passing, 53→18 failing). All four previously returned **no
  verdict at all**.
- **EUPL-1.2**: all 16 apps, zero stray AGPL, zero foreign copyright.
- **Real defects shipped**: 4 openregister authorisation holes · a docudesk IDOR · doriath's
  `grant_type` binding (no client could EVER get a machine token) · shillinq's CSRF route collision ·
  procest's always-empty offline checklist · decidesk's always-0/0/0 vote tallies.

## Waiting on Ruben — one line each

1. Is the **16** right? I excluded `zaakafhandelapp`, `hermiq`, `hrmq`.
2. **openregister #2342** — security fix, red on a gate its own author disputes.
3. **decidesk `motion`/`Amendment`** — the half-done ADR-005 migration means the per-governance-body
   chair guard **has never executed**.
4. **docudesk into openbuild's `additional-apps`?** Fixes 3 of its 4 E2E failures but feeds every job.
5. **openconnector #1150** — 3 UI regressions in SudoThijn's branch: fix, or leave it to him?
6. **ADR-014 is stale AND FALSE** — the appstore schema DOES enumerate EUPL-1.2. Mirrored into 6 apps
   and encoded in gate-28's comment.
7. **launchpad `ResponseHelper`** (218 findings, 62% of what's left) needs a spec change first —
   proposal written, `status: awaiting-human-decision`.
8. **nc-vue `latest` dist-tag = `1.0.0-beta.3`, a VUE 2 build** — a bare `npm i` installs Vue 2.
9. **openbuild's template is a FORK, not stale drift** — reconciliation is a product decision.
10. **`.github#194`** — should a security failure delete the TEST tier? Five options, none chosen.
11. **`.github#190`** — **0 of 20 repos require E2E to pass; 17 of 20 have no branch protection on
    `development` at all.** None of this work can block a merge.
12. **shillinq**: a `type:"report"` page passes `check:manifest` but the renderer cannot render it —
    the validator was widened to match the manifest rather than the renderer.

## Open gate defects filed, not fixed
`.github#158` (FP modes) · `#160` (gate-7 anti-correlated) · `#171` (gate-28 first-`@license` only +
NUL byte) · `#178` (gate-28 fails every frontend-only PR) · `#183` · `#188` (trace/globalTimeout) ·
`#189` (coverage threshold never gated; zero scenarios = 100%) · `#191` (gate-48 matches a REMOVED
comment) · `#192` (**unquoted `eval` — a failing seed exits 0**) · `#194`.

See [[dead-gates]] for the 35 variants and the techniques that found them.

## ⚠️ `test:l10n` is a 36-LOCALE gate — and the convention is REAL translations

larpingapp fails `test:l10n` on **26 missing keys × 36 required locales = 936 translations**
(attendance/check-in strings added in English only). Verified against a repo that PASSES
(opencatalogi): the rare locales carry **genuine** translations, not English fallbacks —
`rm: 'Memorisar'`, `mt: 'Salva'`, `sq: 'Ruaj'`.

🔑 **So every new user-facing string in this fleet costs 36 translations**, including Romansh,
Luxembourgish, Maltese, Irish, Macedonian and Belarusian. That is a real constraint on shipping UI
text, and it is why l10n debt accumulates in exactly the repos doing the most UI work.

**Deliberately NOT auto-generated.** Per CLAUDE.md — *"If you genuinely don't know a translation for
a locale you don't read, ask the user before adding the key"* — mass-producing ~200 strings in six
languages I cannot verify, into a shipped government product, is worse than a red gate. Needs either
a translation resource or a decision to narrow the required-locale set.

⚠️ Same shape blocks **doriath** (`test:l10n`, PR #167 open) and previously **zaakafhandelapp**
(2 keys). opencatalogi is now green.

## portaliq `check:manifest` — diagnosed, fix direction NOT safe to choose alone

`src/manifest.json` widgets carry **`content`**, **`icon`** and (once) **`integrationId`**; page 9
(`Settings`) also has a **top-level `widgets`** key alongside `config`.

The schema (`nextcloud-vue` `src/schemas/app-manifest.schema.json`, `$defs.widgetDef`) sets
**`additionalProperties: false`** and allows only:
`dataSource · iconClass · iconUrl · id · itemApiVersions · props · title · type`

⚠️ **Do not blind-rename `icon` → `iconClass` and `content` → `props.content`.** Which side is
authoritative — schema or manifest — depends on **what the renderer actually reads**, and I could not
confirm that within budget. This is the *inverse* of the shillinq finding (a validator widened to
match the manifest rather than the renderer): here the manifest disagrees with the validator, and
renaming to satisfy the schema would break the UI if the renderer reads `widget.icon`/`widget.content`
directly.

✅ The right first step is to grep nc-vue's page components for `widget.icon` / `widget.content` /
`widget.props`. If the renderer uses the schema's names, the manifest is simply stale and the rename
is safe. If it uses the manifest's names, the **schema** is wrong and this is an nc-vue fix.

### portaliq — RESOLVED which side is authoritative, and it implies a real defect

`CnDetailPage.vue` reads `w.id` and, at line ~2422, spreads **`...(def?.props || {})`**. It does
**not** read `widget.content` or `widget.icon` anywhere.

🔑🔥 So portaliq's widgets carry `content` and `icon` keys **the renderer never reads** — the schema
is authoritative and the manifest is stale. Which means those detail-page widgets are very likely
**rendering empty in production**, exactly the shillinq/decidesk silent-nothing shape, and
`check:manifest` has been telling the truth all along.

⚠️ **But the fix is a BEHAVIOUR CHANGE, not a lint fix.** Moving `content` into `props` would make
inert data **live** for the first time — content that has never been displayed would start
appearing. `icon` → `iconClass` is likely safe; `integrationId` needs a home; page 9's top-level
`widgets` beside `config` needs a decision.

✅ Correct sequence for whoever picks this up:
1. Confirm in a browser that those widgets currently render empty (that is the user-visible claim).
2. Decide per widget whether the `content` was ever meant to display.
3. Then migrate — with a screenshot before/after, because this changes what users see.

**Deliberately not done blind**: satisfying the schema by relocating data the renderer would then
start showing is not a safe unattended change at 3am with no reviewer.

## 🔴🔥🔥🔥 UNRESOLVED AND MINE — the fleet's `min-version` is inconsistent, decide this first

**State right now:** `openregister` declares **`min-version="28"`**. **Twelve leaf apps declare 32**
(openconnector · pipelinq · procest · shillinq · scholiq · decidesk · openbuild · larpingapp ·
nldesign · softwarecatalog · launchpad · portaliq). **The app store enforces `min-version` at
install, so those twelve currently refuse to install on NC28–31 for a reason that no longer exists.**

### How it happened
openregister set `min-version="32"` at **08:18Z** (#2378, *"where the ContextChat interfaces
exist"*). I verified that raise was deliberate and dispatched a fleet sweep applying the rule
*min-version ≥ max floor of declared `<app>` deps*. **openregister#2380 reverted it at 10:02:44Z** —
25 minutes after the sweep started — and the revert's argument **holds**: #2372 had already made the
`ContentProvider` reference container-lazy behind `interface_exists()` guards, and it is not
registered as a `<command>`, so the class header is never read on NC31. The interface really is
absent before 32 (verified: stable31 → 404, stable32/33 → 200, `IUser.php` on 31 → 200 as positive
control) — it simply stopped mattering.

🔑🔥 **I dispatched a fleet-wide change on a fact that was 25 minutes old.** A same-day dependency
change is not a stable premise. **Re-read the premise immediately before acting, and again before
merging.**

### The "evidence" was a ~15-minute artifact
`additional-apps` clones openregister at `ref: development` **at job start**, so jobs straddled the
revert:

| run | cloned OR at | outcome on NC 31.0.14.1 |
|---|---|---|
| shillinq Newman | 10:02:28Z — **15s before** | `cannot be installed…`, 33 failures |
| larpingapp E2E | 10:05:34Z — **after** | `openregister … enabled`, ran fine |

**Same NC version, opposite outcomes.** And the headline numbers I relayed did **not** reproduce:
larpingapp Newman was **10 failed on stable31 AND 10 on stable32** — identical, not 10→22.

### The decision
12 PRs merged at 10:56Z; a **second agent** merged 3 more at 10:58–10:59Z (nldesign#241,
launchpad#67, doriath#178) on repos deliberately left alone. decidesk#421 was held OPEN.

The changes are **safe-direction at runtime** (narrower matrix, higher declared floor — nothing
breaks), but **their stated justification is void**, and dropping `stable31` is real coverage loss if
31 is genuinely supported. **Not reverted unilaterally**: that would be 12+ more fleet-wide changes,
in a contested area, on the same judgement that was already wrong once today.

**Options:** (a) revert the raises and restore stable31 legs; (b) keep 32 and raise openregister to
match, making it a deliberate fleet policy; (c) per-app assessment. **(b) is coherent only if the
fleet genuinely intends to drop NC28–31 support.**

### ❌ CORRECTION to the above — it is a THREE-WAY split, not "twelve at 32"

My "twelve leaf apps declare 32" came from `grep -oE 'min-version="[0-9]+"' | head -1`, which takes
the **first** `min-version` on any element, not `<nextcloud>`'s. Re-measured with
`grep -oE '<nextcloud[^>]*min-version="[0-9]+"'`:

| floor | repos |
|---|---|
| **28** | openregister · pipelinq · procest · decidesk · openbuild · larpingapp · nldesign · portaliq |
| **31** | shillinq · doriath |
| **32** | opencatalogi · openconnector · docudesk · scholiq · softwarecatalog · launchpad |

Several had already been reverted to 28 by the revert wave, and some 32s (scholiq) predate my sweep
entirely. **The inconsistency is real and needs one deliberate decision — but it is not solely mine,
and it is 6 apps above the dependency floor, not 12.**

🔑🔥 **Third sloppy-grep error today.** `grep -c` on an empty API response returned 0 and I read
"unpinned"; a non-recursive listing returned 0 and I read "script absent"; this one took the wrong
element. **A grep that can match the wrong thing fails silently and confidently.** Anchor the
pattern to the element, and assert the input is non-empty before drawing a conclusion.

### ❌❌ SECOND CORRECTION — the min-version split is **NOT MINE**, it predates the session

I recorded this twice as *"INCONSISTENT AND IT'S MY FAULT"*. **Wrong in the self-critical
direction.** Measured: the six repos at 32 have not had `appinfo/info.xml` touched since **June/July
2026** —

| repo | last `info.xml` change |
|---|---|
| opencatalogi | 2026-07-21 |
| scholiq | 2026-07-13 |
| launchpad | 2026-06-24 |
| softwarecatalog | 2026-06-12 |

My sweep never touched them. The raises my sweep **did** make were reverted the same day (those repos
now read 28). So the fleet's 28/31/32 split **predates this session entirely** and is ordinary
pre-existing drift, not sweep damage.

🔑🔥 **Over-attributing blame is an accuracy failure too.** Having been wrong several times in one
session, I reached for "mine" without checking the commit dates — and then propagated that into the
handover as the top decision. **Verify authorship the same way you verify anything else:** the file's
own history, not a plausible narrative.

✅ **Corrected standing state:** the split is real and worth one deliberate decision (openregister
declares **28**; six apps declare **32**, so those six will not install on NC28–31). It is **not**
urgent remediation of a same-day mistake, and it needs no revert of my work — there is nothing of
mine in it.
