---
name: a-component-that-injects-a-context-for-one-check-and-passes-the-prop-for-another
description: "CnAiCompanion injected cnAiContext for isChatPage but handed the child panel the raw context prop, which CnAppRoot never sets, so inside every app shell the panel ran with no page context and silently offered the wrong AI agent."
metadata:
  node_type: memory
  type: reference
  originSessionId: d71d05d7-7669-4ca0-a605-ebc20ff2f143
  modified: 2026-09-19T23:12:39.358Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`CnAppRoot` renders `<CnAiCompanion :chatAppId="chatAppId" />` and deliberately passes **no** `:context`, because it already `provide()`s `cnAiContext` for descendants to inject. `CnAiCompanion` injected that context — but only for its own `isChatPage` computed. One line lower it handed the child panel `:context="context"`, the **prop**, which defaults to `null` in exactly that arrangement.

So inside every app shell the panel ran with no page context, and nothing anywhere errored.

**What made it invisible:** the panel's `relevantAgentOptions` is written to *fail open*. With an empty context it returns EVERY agent rather than none, and the companion selects the first. On the buildiq demo page that was "Hydra Triage", holding only `hydra.*` tools, whose first answer was `This agent's tool grants resolve to no tools`, while "Buildiq builder" and its eight `buildiq_*` tools sat unused at the bottom of the same list. A fail-open fallback turns a wiring bug into a plausible-looking wrong answer.

🔑 **When a component reads the same state two ways, the two ways WILL diverge.** Grep for every use of the injected key and every use of the same-named prop; if both exist, one of them is the bug. The fix was one computed: `effectiveContext() { return this.context || this.cnAiContext || null }`.

🔑 **A prop with `default: null` plus a parent that never passes it is indistinguishable from "no provider".** The consumer cannot tell "nobody configured this" from "my parent uses inject instead".

🔑 **Diagnosis path that worked, in order:** name the render condition (`v-if="probeSucceeded && !isChatPage && isPrimaryCompanion"`), eliminate each term against the live instance (health endpoint answered `200 {"status":"ok"}`, so not the probe), then read the *data* the surviving branch consumes. The agent list showed `Buildiq builder` carried the right tools and the app passed `appId="buildiq"`, which left only the wire between them.

🔑 **The mutation that proves it:** restore `:context="context"` and the new test reddens with `Expected: {"appId": "buildiq"…} Received: null` — the defect itself, on the assertion, not on a setup line. See [[a-mutation-that-reddens-the-setup-line-proves-nothing]].

Fixed in nextcloud-vue #1248, released as 2.55.1 on 2026-09-20. Related: [[a-guard-with-a-full-test-suite-and-no-call-site]], [[a-bug-that-lives-between-two-components-passes-both-unit-tests]], [[an-identifier-rendered-where-prose-was-expected]].
