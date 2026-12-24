---
name: the-app-id-channel-inventory
description: The 10+ places a Nextcloud app id is DERIVED rather than written, and the 5 syntaxes one value hid behind — sweep all of them up front instead of discovering them one CI round at a time
metadata:
  node_type: memory
  type: reference
  hub: hub_blast-radius
  visibility: public
---

An app-id rename is not a text substitution. The id is **derived** in places a
grep for `'oldid'` never reaches. Build this inventory FIRST and sweep it in one
pass; discovering these one CI round at a time cost most of 2026-08-23.

## Channels where the FIRST ARGUMENT is the app id (all move)

| Channel | Example |
|---|---|
| template assets | `script('oldid','admin')`, `style(...)` |
| route names | `linkToRoute('oldid.font.css')` — `<appid>.<controller>.<method>` |
| initial state (PHP→JS) | `provideInitialState` ⇄ `loadState('oldid', key, default)` |
| initial-state DOM id | `#initial-state-<appid>-<key>` |
| app web root | `OC.filePath('oldid',…)`, `OC.linkTo('oldid',…)` |
| filesystem / images | `getAppPath('oldid')`, `imagePath('oldid',…)`, `getAppVersion('oldid')` |
| served asset URLs | `addStyle()` ⇒ `/apps/<appid>/css/...` (tests filtering on `/oldid/`) |
| occ in CI | `occ config:app:set oldid key --value x` |
| workflow inputs | `app-name: oldid` in EVERY workflow (release.yml only fires on a tag) |
| the app's own id in a LIST | `PROTECTED_IDS = ['oldid','settings','theming']` |
| browser storage | `localStorage['cn-walkthrough-seen:<appid>']` |

⚠️ **Named arguments defeat the obvious grep.** `getAppPath(appId: 'oldid')` does
not match `getAppPath('oldid'`. Sweep both forms.

## The same FROZEN value hid behind five syntaxes (buildiq)

The OpenRegister register slug stayed `openbuild` while the app id moved. It
appeared as:

1. plain URL — `objects/buildiq/application`
2. Postman **path array** — `"objects","buildiq","application"` (Postman builds
   from the array, NOT from `raw`)
3. escaped JSON **request body** — `\"register\": \"buildiq\"`
4. escaped **regex** — `/\/api\/objects\/buildiq\//` (the plain string never appears)
5. exported **TS constant** — `export const BUILDIQ_REGISTER_SLUG = 'buildiq'`

🔑 **A grep for the URL shape finds #1 and misses #2–#5.**

## Stored FQCNs — the failure is silent AND security-relevant

Class names persisted in DATA (not code) are resolved at runtime:
- `jobClass` on OpenRegister job objects (integriq)
- lifecycle **guard tags** in `lib/Settings/*_register.json` (buildiq) —
  `OCA\OldNs\Lifecycle\ApplicationVersionOwnerGuard` failed to resolve, so an
  ownership guard silently stopped running **at the moment it should have made
  an authorisation decision**.

A grep over `lib/**/*.php` never sees these: the descriptor is DATA.

## Method
1. Sweep the channel table above (both positional and named-argument forms).
2. Grep the FROZEN values in all five syntaxes, not just the plain one.
3. Grep `OCA\\OldNs` inside `lib/Settings/*.json` and any seed/config JSON.
4. Only then run CI.

Related: [[x-openregister-app-is-load-bearing]],
[[a-rename-detonates-every-diff-scoped-gate]],
[[a-cross-app-id-reference-is-a-runtime-lookup]]

## Two more channels a rename reaches, found 2026-08-24

🔴 **THE RELEASE WORKFLOW'S `app-name:` INPUT.** planninq's converged `release.yml` still said `app-name: planix` in all three callers (unstable/beta/stable). The branch was cut before the rename, and nothing fails until a release actually runs — a release workflow only proves itself by releasing, so this would have published every future version under a name nothing answers to. 🔑 **a long-lived branch carries the PRE-rename spelling of every channel it touches; re-check them at merge time, not at branch time.**

⚠️ **A CI provisioning list names a SIBLING app by id.** `additional-apps: [{"repo":…,"app":"nldesign",…}]` — the repo slug redirects after a rename, so the clone succeeds and only `occ app:enable <id>` breaks. And the right answer differs **per app AND per ref**: portaliq pinned the theme app to `development` (id had moved) while buildiq pinned docudesk to `main` (id had NOT). Generalising from one to the other would have broken a working config.

✅ **Frozen and correct to leave alone:** `cname: <old>.conduction.nl` in documentation.yml is a live DNS record, not a stale reference.

**The dev compose mount folder is a channel too (2026-09-29).** After thematiq's id moved from `nldesign`, `.github/docker-compose.yml` still mounted `../nldesign` at `custom_apps/nldesign`. Nextcloud finds an app by its folder name, so the instance saw neither name and thematiq was absent from `occ app:list`. Fixed in .github#814 (mount at `custom_apps/thematiq`); the first `occ upgrade` then ran thematiq's `MigrateAppConfigKeys`. The stack's compose project name is `openregister`: recreating with another `-p` creates stray empty volumes (it made `github_db`).
