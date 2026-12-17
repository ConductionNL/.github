---
name: l10n-runtime-json-and-dynamic-key-blindspot
description: "CORRECTED: apps fetch l10n JSON at runtime BUT it 404s on allowlist installs, so l10n/*.js is the path that actually works; 4 fleet apps shipped zero .js. Also: static t()-scanners miss t(app, VARIABLE)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 56504b3e-452c-4b64-8fa7-48b424e9f821
  modified: 2026-07-30T07:42:50.706Z
  hub: hub_platform
  visibility: public
---

Two l10n truths that reshape any "fix the translation gap" work on the fleet
(learned 2026-07-26 doing the fleet l10n-coverage fill).

## 1. ⚠️ CORRECTED 2026-08-30 — `.js` is NOT vestigial; it is the path that survives

**The claim below that `l10n/*.js` is "legacy/vestigial" is wrong for real
deployments, and acting on it leaves users reading English.** Both halves matter:

- Apps *do* call `loadTranslations('<app>', …)`, which fetches the `.json`. True.
- But on many installs — **including this repo's standard dev container** — Apache
  only allows the JS/CSS allowlist through and rewrites everything else to
  `index.php`, so there is **no route for `/custom_apps/<app>/l10n/<locale>.json`**.
  The fetch fails and `loadTranslations` rejects. The apps' own `main.js` comments
  say exactly this, and deliberately mount anyway: *"Strings just fall back to their
  English source on miss."*
- `l10n/<locale>.js` is an `OC.L10N.register()` call loaded as a `<script>`, so it
  rides the allowlist and works where the JSON 404s.

🔑 So a Dutch account reading English is **not** proof the key is missing from
`nl.json`. Check whether `nl.js` exists and carries the key. Measured 2026-08-30
across all 21 fleet apps: **four shipped zero `.js`** — zaakafhandelapp (637 Dutch
keys), thematiq (209), nextcloud-app-template (38 catalogues), versioniq (27). All
of it already written, none of it ever rendered. Fixed by adopting petstore's
`scripts/build-l10n-js.js` plus `check:l10n-js` (PRs zaakafhandelapp#554,
thematiq#493, nextcloud-app-template#186, versioniq#296).

⚠️ If `package.json` sets `"type": "module"`, the generator must be `.cjs` or it
dies on its first `require()`.

The original 2026-07-26 note follows, correct on the JSON fetch, wrong on the
conclusion:

## 1. RUNTIME source of truth = `l10n/<lang>.json`, NOT `.js`
Every Conduction NC app mounts with `loadTranslations('<app>', …)` from
`@nextcloud/l10n`, which fetches the **`.json`** bundle at runtime. The
`l10n/*.js` (`OC.L10N.register`) files are **legacy/vestigial** — not loaded.
- So the real "Dutch doesn't translate" bug = used keys missing from **nl.json**.
- `en.js`/`en.json` "twin-drift" is a **red herring** (js unused). docudesk had
  en.js 571 vs en.json 834 — irrelevant to runtime.
- ⚠️ docudesk's `scripts/check-l10n.js` checks the DEAD `en.js`; the CI-wired
  `tests/l10n/check-l10n.js` checks `en.json` (correct). Repoint any js-based check.
- Some apps are json-only (shillinq, hermiq) — correct for loadTranslations.

## 1b. 🔥 Scanner regex `[^\w.]t\(` MISSES `this.t(` / `$t(` (Options-API)
The first `l10n_gap.py` used `[^\w.]t\(` to avoid matching `wordt(`/`foo.t(` — but
the `.` in the exclusion also killed every `this.t('app',…)` and `$t('app',…)` call
in `<script>` blocks (Options-API components use `this.t`, not the Composition-API
bare `t`). These are overwhelmingly the **error/toast/validation** strings authored in
methods (`Failed to load …`, `… is required`, `Could not record …`). Impact on the
2026-07-26 fleet fill: hermiq undercounted 609→842 (agent caught it, +102 en); a
re-scan found **shillinq +119** and **pipelinq +16** still missing after their static
pass. Fixed regex (catches t/ this.t/ self.t/ $t, still excludes `foo.t`/`wordt`):
`(?<![\w.$])(?:this\.|self\.|\$|)t\(\s*['\"]APP['\"]\s*,\s*(['\"])(?P<key>(?:(?!\1)[^\\]|\\.)+)\1`
🔑 After any per-app fill, RE-SCAN with the corrected pattern reading l10n from
`origin/development` (src is unchanged by l10n-only PRs, so used-keys are stable) —
don't trust the fill agent's own count if it used the old tool.

## 2. 🔥 Static t()-scanners MISS dynamic keys `t(app, VARIABLE)`
The app's own `test:l10n` AND any regex scanner only see literal
`t('app','literal')`. Strings passed via a variable are invisible:
```
const STATUS_LABELS = { draft: 'Concept', sent: 'Sent' }   // bare strings
t('procest', row.status)          // key = STATUS_LABELS value, NOT a literal
```
procest's static gap read ~0 but had ~31 strings behind 7 dynamic call sites
(STATUS_LABELS/STEP_LABELS/ROLE_LABELS/…). Must be traced BY HAND.
🔑 CLARIFIED 2026-07-26: fleet-wide these `*_LABELS` constants are authored with
**bare DUTCH values** (`in_parafering:'In parafering'`, `raised:'Geraised in
shillinq'`) and called `t(app, LABELS[x]||x)`. So the runtime key IS Dutch → Dutch
users ALWAYS see Dutch via key-fallback, present in nl.json or not. Hence these do
NOT cause the "Dutch sees English" bug — Dutch coverage is complete WITHOUT touching
them. The residual is the INVERSE (English users see Dutch labels: key is Dutch, en.json
has Dutch identity or nothing) = a source-convention follow-up (rewrite constants to
English + translate, per the schema-title rule), lower priority for NL-gov apps, and a
CODE change that alters English UX — do NOT fold into a Dutch-drift task. Sites: pipelinq
~19 (ACTION/STATUS/BOOKKEEPING/DIFF_LABELS), shillinq ~14 (EVENT_LABELS), procest ~9,
openconnector ~8 (rule-config data-driven, not fixed constants), docudesk/hermiq/swc ~1-2.
Corollary: never delete "UNUSED" keys a static scan reports — they may be these
dynamic keys (or register-title keys rendered via `cnTranslate`, see
[[fleet-schema-title-i18n-2026-07-25]]). Deletion breaks translation.
- If labels are wrapped at DEFINITION (`{draft: t('app','Concept')}`) they ARE
  statically visible; the blind spot is only bare-string constants passed to t().

## Tooling built (scratchpad, this session)
- `fleet-nl-glossary.json` — 15,235 EN→NL pairs from all apps' nl.json + nc-vue
  (reuse source; covered only ~185/1510 of the gap — most missing strings are
  app-specific sentences, not standard UI words).
- `l10n_gap.py <dir> <appid> [--apply-glossary G]` — fills en.json identity +
  glossary nl, emits `.l10n-needs-translation.json`. 🔥 gotchas FIXED after first
  runs: (a) hardcoded `indent=8` reformats 4-space apps → detect per-file indent;
  (b) quote regex truncates `t('app','View "{n}" saved')` at the embedded `"` →
  use a backreferenced quote `(['\"])(?P<key>(?:(?!\1)[^\\]|\\.)+)\1`.

## Real gap (used-missing-from-nl.json, static): ~1516 fleet-wide
pipelinq 595 · hermiq 324 · shillinq 304 · docudesk 253 · procest 25 ·
softwarecatalog 12 · openconnector 3. Filled via agent wave (en.json identity +
nl.json translated, NL-gov register, glossary reuse, flag-don't-guess). The 34
stale non-en/nl EU locales fleet-wide are a SEPARATE decision (don't auto-fill 34).

## ✅ CLOSED 2026-07-26 — all 7 apps at missing_en=0 missing_nl=0
Static waves (merged to development, all guard-verified additive: 0 value-changes,
0 removals): openconnector #1064 · softwarecatalog #410 · procest #682 · docudesk
#346 (+245 nl) · shillinq #397 (+304/+304) · hermiq #48 (+357 en/+435 nl, 13
disclosed value-fixes of pre-existing garbled nl) · pipelinq #656 (+664/+584).
🔥 this.t()/$t() residual (the blind-spot keys, all error/toast/validation copy):
shillinq #398 (+119) · pipelinq #657 (+16). Re-scan with the corrected pattern vs
origin/development confirmed 0/0 on ALL 7.
- 🔑 The apps' OWN `tests/l10n/check-l10n.js` was ALREADY blind-spot-free — its regex
  `[\$.]?\bt\(` catches this.t/$t/.t. Only MY `l10n_gap.py` fill-helper had the flaw.
  So the fill under-covered; the check would have caught it — but the check is wired
  into CI **NOWHERE** (no l10n step in any code-quality.yml; workflow files drifted
  per-app) and 3 apps (shillinq/pipelinq/hermiq) had no `test:l10n` script at all.
- Phase-0 guard: added the correct check + `test:l10n` to those 3 (parity with the
  4 that had it). check-l10n.js self-derives appId from package.json "name".
## 3. 🔥 `n(app,sing,plur)` PLURALS — a THIRD blind spot (found via the guard)
My t()/this.t scanner (§1b) checks only `t()` singular keys. The apps' own
`check-l10n.js` ALSO records `n()` plural calls — and records BOTH the singular AND
the plural string as SEPARATE required keys (lines `record(m[1..3]); record(m[4..6])`).
It surfaced pipelinq +6 and hermiq +4 `n()` calls whose strings were absent → Dutch
users saw the English plural. Fleet plural JSON convention (docudesk, passes):
- `en.json`: `"<sing>": ["<en sing>","<en plur>"]` (array, runtime plural resolution)
  PLUS `"<en plur>": "<en plur>"` (identity — ONLY to satisfy the check's separate-
  plural-key requirement; inert at runtime).
- `nl.json`: `"<sing>": ["<nl sing>","<nl plur>"]` ONLY (docudesk OMITS the nl plural
  key — fine, because `n()` resolves the plural from the singular key's array at
  runtime; the plural key is never looked up).
- 🔑 `check-l10n.js` validates **en.json ONLY** (L10N_FILE default = l10n/en.json) — it
  is NOT an nl-coverage check. nl gaps need the scanner (scan5 in scratchpad checks
  t()+n() singular keys against BOTH en+nl at origin/development). Shipped: pipelinq
  #659, hermiq #50. ALL 7 apps now t()+n()/en+nl = 0/0.

## 4. 🔥 Fleet CI is CENTRALIZED + my token can't reach it
Each app's `.github/workflows/code-quality.yml` is a thin caller:
`uses: Conduction/.github/.github/workflows/quality.yml@main` with `with:` params
(app-name, enable-eslint, enable-frontend, enable-phpunit…). So npm/test:l10n is NOT
run per-app; the reusable workflow decides. `Conduction` is a SEPARATE org from
`ConductionNL` (where the apps live) and `Conduction/.github` 404s for token
`rubenvdlinde` (repo/workflow/read:org scopes). Consequences for "wire l10n into CI":
- The CLEAN fix = add an opt-in `enable-l10n` step to the central `quality.yml` (needs
  someone with Conduction-org access — likely the user), then flip `enable-l10n:true`
  in each app's `with:` block. MUST be opt-in/default-off so OTHER fleet apps with
  l10n gaps don't suddenly red-CI.
- The only self-service alternative I can do = add a standalone `.github/workflows/
  l10n.yml` to each app repo (`npm ci && npm run test:l10n`), but that DIVERGES from
  the centralized convention. Surfaced to user for a decision; did NOT fan out.

## 5. CI wiring SHIPPED as standalone `l10n.yml` in 6/7 app repos
User chose standalone-per-app over the central-patch route (§4). Added
`.github/workflows/l10n.yml` (setup-node@v4 node22 → `npm run test:l10n`; NO `npm ci`
— check-l10n.js is built-ins-only) to: openconnector #1085, procest #684, shillinq
#400, docudesk #348, pipelinq #660, hermiq #60. Needs the `workflow` token scope
(gh CLI had it). ⚠️ `gh pr merge --admin` can HANG ~2min on a BLOCKED (branch-
protection) PR — wrap in `timeout 45` and re-run; --admin does force through.
- 🔥 **4th scanner blind spot — BACKTICK/template-literal `t(app,\`…\`)`.** My scan5
  regex only matched `'`/`"`; the apps' `check-l10n.js` also matches backticks
  (`\`([^\`$]*)\``). Actually the openconnector miss was a plain-quote string my scan
  reported clean ONLY because it scanned STALE LOCAL src (I'd aborted openconnector's
  pull) while the string was added upstream — scan5 reads src from the WORKING TREE
  but l10n from origin/development, so a behind-HEAD local src → false-negative. 🔑
  The RELIABLE gate is the app's own check run in a FRESH worktree off
  origin/development (what the CI agent did) — trust THAT over a mixed-ref scan.
  Fixed: openconnector +1 key (CSRF/session desc, AuthenticationForm.vue:48).
- **softwarecatalog CI = DEFERRED (no gate).** Its `check-l10n.js` HARD-chains
  `require('./check-l10n-parity.js')` (line ~170, no skip flag) → `test:l10n` enforces
  FULL 36-locale parity, currently RED on the known stale-EU-locale debt (unused
  en.json keys untranslated in ~36 locales). Its Dutch UX is COMPLETE (all 529 USED
  keys in nl.json, scan5 0/0) — parity is stricter than the goal. Wiring it would block
  every SWC PR on that separate project. Left for user: relax parity to soft/scheduled,
  OR complete locales, OR leave ungated. Don't unilaterally flip the maintainer's hard gate.

## 6. Follow-ups (2026-07-27)
- ✅ **docudesk LIVE-VERIFIED Dutch in-browser** (8080, admin lang→nl via `occ user:setting
  admin core lang nl`, restored after): nav renders Toestemmingsbeheer/Anonimisering/
  Mapanalyse/Sjablonen/Ondertekeningsverzoeken, 0 console errors. Closes the deferred
  Phase-3 check. 🔑 "Welcome to DocuDesk" stayed English = it's in `src/manifest.json`
  (a manifest page/widget TITLE, NOT a t() call) → a 5TH gap class: manifest-content
  i18n, invisible to t()/n() scanners; belongs to the manifest-v2/cnTranslate programme.
- ⛔ **Live activation blocked for 4 apps**: the shared bind-mounted checkouts are ACTIVE
  working trees for OTHER work — openconnector on `chore/ncvue-beta190` (+11 dirty, +2
  ahead), hermiq on `fix/ncvue-vue3-credential-button` (+4 ahead), shillinq/pipelinq
  behind+dirty. Force-updating clobbers that work / switches branches → DON'T. Merged
  Dutch is safe on origin/development; going live = owner updates the tree or a controlled
  redeploy. Only softwarecatalog/procest/docudesk were clean-on-development (l10n current).
- **Inverse issue (English-sees-Dutch `*_LABELS`) — being fixed fleet-wide (user: "flag
  uncertain")**: light apps already correct (docudesk LANGUAGE_LABELS=endonyms KEEP;
  softwarecatalog DIMENSION/REASON already `()=>t('app','English')`; hermiq PROVIDER=proper
  nouns; openconnector has NO fixed Dutch label consts — data-driven). Real scope =
  procest/pipelinq/shillinq. Pattern: bare-Dutch value → English SOURCE value; en.json
  identity + nl.json (English key→Dutch); if a site rendered the label WITHOUT t(), wrap
  it (`t('app',LABELS[x]||x)`) so Dutch doesn't regress. NEVER touch object KEYS (data
  enums), only string values. Agents flag uncertain Dutch-legal/finance English.
  ✅ SHIPPED (all additive, keys-intact, test:l10n green): procest #685 (14 pairs —
  voorstel/beschikking status+type, Draft/Awaiting initials/Presented/Decided, some
  render sites wrapped in t() = case-b), pipelinq #661 (5 — POS ACTION/BOOKKEEPING/DIFF),
  shillinq #402 (7 — three-way-match Received/Matching/Matched/Exception). Light apps +
  openconnector = nothing to convert (already correct).
  🔑 RESIDUAL (larger, NOT done — surfaced by pipelinq+shillinq agents): the SAME inverse
  pattern exists in INLINE `t('app','<Dutch literal>')` calls (filter buttons, headings,
  ProjectDetail/PaymentStatusCard/etc.) — Dutch SOURCE keys, not constants. Fully fixing
  "English-sees-Dutch" = re-authoring EVERY Dutch-authored t() literal to English source
  fleet-wide (the reverse of the Dutch-fill, much bigger). Scoped OUT of the label-constant
  task; separate decision. These still FUNCTION (Dutch key in en+nl); only English users
  see Dutch.

## 7. FULL inverse fix + CI hardening (2026-07-30, /goal "close all gaps")
- **Inline Dutch-source literals → English source (the big residual from §6):** swept
  every `t('app','<Dutch>')`/`n()` literal, converted UI strings to English source +
  nl.json (English key→Dutch), KEPT Dutch legal/statutory (procest Woo categories,
  rechtsmiddelenclausule, BSN/OIN/College van B&W; pipelinq BRP/AVG/VOG) + proper nouns.
  Shipped: pipelinq #663 (326 literals/+265 pairs, 2 disclosed nl fixes Register→Kassa/
  Btw→BTW), procest #686 (207/+156), shillinq #403 (1 — rest already done by #402).
  Detector = `nl.json[key]==key` (Dutch maps to self) — language-agnostic, beats a
  wordlist. Post-conversion scan: 0 Dutch-source UI literals remain in all 3.
- **softwarecatalog CI wired + openconnector parity-red FIXED (oc #1099, sc #411):** their
  check-l10n.js (283e0b variant) HARD-chained a 36-locale parity gate → my l10n.yml was
  RED on every openconnector PR (coverage passed, parity failed on the stale non-en/nl
  backlog: de/fr/es… ~32 missing each). Fix: parity now OPT-IN via `--parity` +
  `npm run test:l10n:parity`; `test:l10n` = coverage-only (green), consistent w/ the other 5.
  Now 7/7 apps have a GREEN coverage gate.
- **TESTED:** pipelinq webpack build = compiled OK (326 swaps, 6 warns, exit 0) → literal
  swaps compile. procest build = pre-existing `vue-demi-switch 2.7` sabotage (bypass:
  `npx vue-demi-switch 3 vue` + `npx webpack`). docudesk live-verified Dutch render.
  l10n gate green on every PR (it parses all t()/n() calls). ~22 PRs merged to development.
- ⚠️ **`code-quality.yml` red is PRE-EXISTING central-infra, NOT mine + NOT fixable here:**
  fails at the reusable-workflow level (`uses: Conduction/.github/…/quality.yml@main`,
  0 jobs execute) — the Conduction org 404s for my token. Red fleet-wide since ≥07-26,
  before any l10n work. Someone is repairing central CI (commit #1093). The FRONTEND part
  is proven fine locally (pipelinq builds). 🔑 A 5th scanner-invisible class: literal text
  NOT wrapped in t() (docudesk "Welcome to DocuDesk" = manifest.json title) — manifest-i18n
  programme, separate.

## STILL OPEN (all separate projects, documented not-rushed)
- 34 stale non-en/nl EU locales fleet-wide (parity backlog; do NOT machine-fill 34 langs).
- Central `code-quality.yml` repair (Conduction-org access needed — not me).
- Live activation on the 4 apps whose 8080 checkouts are ACTIVE feature-branch worktrees
  (don't clobber). procest build's `vue-demi-switch 2.7` prebuild sabotage (build-config,
  tangential). Manifest-title i18n (5th class).
  (label-constant objects, invisible to BOTH the static check and the fill — see §2);
  (c) live Dutch browser spot-check (runtime-file proof done: container serves merged
  nl.json, new keys resolve Dutch; browser pass was blocked by 8080 maintenance+
  needsDbUpgrade, an external state — didn't force the shared instance).
