---
name: a-skipped-case-that-set-a-flag-nobody-read
description: "openregister's newman flow-engine suite set `<case>_skipped` and never read it, so hermiq's only engine-level coverage was skipped in every CI run while the suite reported green. Plus: a Vue-2 router walk in a Vue-3 app, silent behind .catch(() => undefined)."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-12T09:19:46.167Z
  hub: hub_gates-tests-e2e-and-coverage
  visibility: public
---

2026-08-12, openregister #2444 / hermiq #185.

## A skip flag nobody read

The newman flow-engine collection guards its AI case on an `agent` fixture and,
when absent, does:

    console.log('SKIP …: no agent fixture (hermiq/ollama absent)')
    pm.collectionVariables.set('case_mailbox_summary_ai_skipped', '1')

🔑🔥 **That variable was SET and never READ.** The only trace of a skip was a
`console.log`, so a run where the case never executed produced the *same
all-green summary* as one where it did. The fixture request itself closes with
`pm.test('agent fixture resolved (or hermiq absent)', () => pm.expect(true).to.be.true)`
— an assertion that cannot fail.

openregister's CI **never installs hermiq** (`grep -rn hermiq .github/workflows/*.yml`
returns only an unrelated comment). So the POST to `/objects/hermiq/agent`
fails, `agent` stays empty, and the case has been skipped every run.

⚠️ **Consequence for hermiq#185's coverage table:** it records `agent-step` as
"✅ executed through the engine" and `workload-step` as "❌ never". The truer
statement is that **in CI neither has been**. The ✅ was true only on a
developer box with hermiq + Ollama.

**Fix shape:** a `98 — coverage` folder that puts `COVERAGE: N of M cases
executed` in a TEST TITLE (so it reaches the run summary, not just stdout) and
**fails when a case skipped without declaring a prerequisite**. It deliberately
does not fail today's declared skip — it stops the NEXT one being invisible.

## Same day, same file family: a Vue 2 walk in a Vue 3 app

`synced-from-leaf.spec.ts` navigated by scanning every element for
`el.__vue__.$router`. OpenRegister is **Vue 3** (`"vue": "^3.5.0"`), where that
internal does not exist — and the call ended in `.catch(() => undefined)`, so
the navigation never happened *silently*. The first visible symptom was an
Integrations tab timing out 30s later on a page that had never left the index.

🔑 The comment DIRECTLY ABOVE it warned about exactly this failure mode for a
different reason ("every failure downstream is silent because each step ends in
`.catch(() => undefined)`") and the next block did it again.

✅ `createWebHashHistory()` means the route is in the fragment, so a plain
`page.goto(...#/objects/…)` IS the client-side navigation — no router handle,
nothing that can fall silent.

## Also fixed in the same sweep

⚠️ **`page.getByText(name)` on a server-paginated list measures PAGE SIZE, not
presence.** `createViaUi()` in journeys.spec.ts already said so and asks the API
by name instead; `editViaUi`/`singleDeleteViaUi` still scanned page 1 and broke
the moment the list grew past 20. Sorting and the in-list search box do NOT
help — both are client-side over the loaded page (#996). The pager is the only
control that re-queries. See `walkToRow()` in `workflows/source-mapping-crud.spec.ts`.

🔑 A test asserting `expect(res.status()).toBe(200)` for a **made-up uuid**
conflates "exists but has no children" with "does not exist". The second is a
404. It passed only while the endpoint 500'd and the suite never ran.

## ⚠️🔥 `simplexml_load_file()` FAILS inside a booted Nextcloud

A test that parsed `appinfo/info.xml` passed locally and failed in CI with
"should parse" — on XML that is valid (`xml.dom.minidom` parses it, no comment
holds a double hyphen).

🔑 **`simplexml_load_file()` resolves the DOCUMENT ITSELF through libxml's
external-entity loader**, and NC pins that loader to return null
(`lib/base.php`, `libxml_set_external_entity_loader`). Proved both halves under
an explicitly pinned null loader:

    simplexml_load_file   → false   "Failed to load external entity because
                                     the resolver function returned null"
    simplexml_load_string → true

✅ **`simplexml_load_string(file_get_contents($path))`** sidesteps it. The
difference only appears once a server has booted — i.e. in CI and not in a bare
local run — so it reads as "my XML is broken" when nothing is.

Related: [[a-flag-that-was-never-set-suppressed-6-tests]],
[[a-guard-cited-as-authority-that-never-ran]],
[[every-coverage-number-is-a-floor]].
