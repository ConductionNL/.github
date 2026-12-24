---
name: openbuild-ui-build-test-2026-07-17
description: "Full OpenBuild UI build test (app→pages→menu→schema→widget→alter→AI-context): 3 fixes + 3 issues; the AI DOES resolve 'this app' from cnAiContext"
metadata:
  node_type: memory
  type: reference
  originSessionId: 78f43279-c7e3-4c1f-986c-92330e3f6ec2
  hub: hub_history
  visibility: public
---

Overnight 07-16/17: drove the WHOLE OpenBuild build loop through the UI with Playwright. Every step was blocked by a real defect first. All DB-verified (never the model's/UI's word).

## ✅ THE ANSWER: the AI *does* know which page you are on
Prompt said **"THIS app (the one I am looking at right now)"**, never named it; request carried only the context snapshot. Claude resolved it and edited the RIGHT app AND the right version:
`development -> [Dashboard, MessagesIndex, form-page-3, ('Loans','index')]` ; `production` untouched.
- 🔑 Chain: `CnAppRoot` provides **`cnAiContext`** = `{appId:'openbuild-library-desk', pageKind:'dashboard', route:{path}}` (**no objectUuid at all**) → chat/send **`context`** param → `Engine` → `ResponseGenerationHandler` injects `"CURRENT APP CONTEXT (this is where the user is RIGHT NOW — prefer tools that match this app)"` into the system prompt.
- ⚠️ **openbuild#172's cnAiContext claim DOES NOT REPRODUCE** (I'd filed it second-hand; corrected + retracted on the issue). Its slug-collision half = #173.

## 🔥 FIXED (3)
1. **openbuild#173** — `openbuild/application` resolved to **hrmq's** `Application` schema (id 28). hrmq's import had **overwritten OpenBuild's schema row** (magic table `206_28` still had OpenBuild's columns + 29 apps = proof of direction). ⇒ no app creatable AND every slug lookup returned 0 ⇒ `/versions` + `/manifest` 404 for ALL 29 apps ⇒ builder dead. **Cause: the two apps' constants differ only by CASE** (`'application'` vs `'Application'`); OR's uniqueness is `UNIQUE(organisation, slug)` **case-SENSITIVE** but its lookup is **case-INsensitive** → import silently took the row over. Fixed by data surgery: 28→openbuild (`required:[slug,name]` restored from `lib/Settings/openbuild_register.json`), new 4600→hrmq (`Application`), hrmq's 1 row migrated FIRST. **Left in place** (creation works). Durable fix still needed in OR (make lookup+uniqueness agree; refuse import takeover of another app's schema).
2. **openbuild#174 → PR #175** — Page designer showed "No pages yet" for an app WITH pages, and offered to Save that over the real manifest. `created()` called `resolveVersion()` + `load()` **without awaiting**; load() seeds the manifest from `applicationVersion` ONCE. Not flaky: `fetchDefaultVersion()` = 2 round trips vs load()'s 1, so the version reliably lands last. 🔥 **24 green tests never caught it: the spec's fake returned the version already resolved, SYNCHRONOUSLY** — impossible in production. New spec models a macrotask resolve and FAILS on the old code.
3. **nc-vue PR #233** — `CnDetailPage.hasDefaultSlotContent` read only `$slots.default`; **a scoped slot lands ONLY in `$scopedSlots`** (Vue 2) — which is exactly how `CnPageRenderer` passes a manifest page's `slots.default`. ⇒ `isCreateMode` true ⇒ **a "create Application" dialog covered the designer on every load**, and Escape/Cancel navigated OUT of the route ⇒ designer unusable by pointer. Probe the scoped slot by INVOKING it (Vue 2.6 mirrors normal slots onto `$scopedSlots`, so presence alone would kill the ADR-062 create archetype).

## 📋 FILED (3)
- **#176** — per-app **Schemas** page (`/builder/:slug/schemas`) is `type:index` + `schema:"application"` ⇒ lists ALL 30 Applications + "Add Application" instead of the app's schemas. **No UI path to add a schema.** The detail designer (`/schemas/:schemaId`, has `slots.default`) works fine.
- **#177** — a field **can never be made Required**: `required_added` is a breaking change ⇒ OR 409 `acknowledgeBreaking required`; the designer never sends it and **discards the reason** (console: every field `undefined`) ⇒ user sees only "Failed to save schema".
- **#178** — **AI copilot always times out (120s)**: its LLM call is deferred to a TaskProcessing background job = **no session** ⇒ the broker refuses the personal credential. Controlled proof: same credential/agent/executionMode — **interactive `chat/send` → 200 `CRED-OK`**, background job → "credential broker refused to resolve it". Also: **no cron on the dev box** (`SynchronousBackgroundJob` last_run=1970) so tasks sit `status:1` forever; force with `occ background-job:execute <id> --force-execute`. `hermiq:text2text` IS the `core:text2text` provider and IS `ISynchronousProvider`.

## 🔑 UI-test mechanics (Playwright, this codebase)
- **The designer's field rows have NO placeholders on the name input** — I typed `isbn` into the **Format** field (`placeholder:"email, uri, date, …"`) and the component's `staged.fields` showed `name:""` while the DOM showed my text. **Always assert the COMPONENT state (`staged`/`manifest`), never the DOM value.** Name inputs sat at index 32/40/48 (stride 8).
- Widgets live at **`page.config.widgets`**, not `page.widgets`.
- The designer's **inline validation names the exact JSON pointer** (`/pages/0/config/widgets/0/id: must be a non-empty string`) — read it instead of guessing.
- NC switches: the `<input type=checkbox>` is covered by its label → click `#checkbox-radio-switch-*-label`.
- The global **AI companion FAB overlaps** the copilot's Send button → submit with Enter.
- Screenshots ARE retrievable: the MCP writes to the CWD, e.g. `apps-extra/designer-modal.jpeg` — **Read the image instead of doing DOM archaeology** (cost me ~15 tool calls).
- `openbuild` deployed copy = `openregister/custom_apps/openbuild` (bind-mounted, NOT a repo); the **repo** is `apps-extra/openbuild`. Its js is **chunked ESM** → deploy the WHOLE `js/` dir or you get 404s on `openbuild-vendors-*.js`.
- ⚠️ nc-vue repo config sets `credential.helper=` (**empty** → resets the chain) → push fails "could not read Username"; use `git -c credential.helper=store push`.
- ⚠️ Codeberg API POSTs started timing out at ~2min under volume → write the body to a file and `curl --max-time 90 --data @file`.
