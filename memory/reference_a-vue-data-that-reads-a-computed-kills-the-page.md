---
name: a-vue-data-that-reads-a-computed-kills-the-page
description: "data() reading a computed throws during construction — and the e2e failure names the HOST PAGE, never the component that threw"
metadata:
  node_type: memory
  type: reference
  originSessionId: 714b42bd-1355-4852-af2e-c00fbec60270
  modified: 2026-08-20T21:09:14.389Z
  hub: hub_ui-layer-traps
  visibility: public
---

🔴🔥 **`data()` RUNS BEFORE COMPUTEDS. READING ONE THERE IS `undefined`.**

2026-08-20, hermiq `AgentFormModal.vue`. `data()` called `blankForm()`, which
called a helper that read the `voiceEngineOptions` **computed** to resolve a
picker's `{value,label}` object. Vue 3 Options API initialises `data` first, so
that was `undefined` and `.find()` threw *while the component was being
created*.

🔑 **THE FAILURE NAMES THE WRONG THING.** A throw during construction takes down
whatever was rendering it, so two Playwright specs failed on the agents
**index** — `AgentCatalog mounts at /agents`, `Agents index renders` — with no
mention of a modal anywhere in the output. I went looking at the index first.
When a page dies and the diff only touched a child component, suspect a
construction-time throw in the child.

⚠️ **Unit tests could not see it.** The component was never mounted in a unit
test; the e2e suite was the only thing that ran it. Cheap tests passed, the
expensive one earned its keep.

## The repair

Store the VALUE in `form`, expose the picker's option object through a get/set
**computed**. That is the shape `providerOption` in the same file already used —
the bug came from inventing a second pattern beside an existing one.

```js
// data() → form.voiceInputEngine = 'auto'      (a plain string)
voiceInputEngineOption: {
  get() { return this.optionForEngine(this.form.voiceInputEngine) },
  set(o) { this.form.voiceInputEngine = o ? o.value : 'auto' },
}
```

🔑 **Nothing in `data()` may reach for a computed.** Globals installed via
`app.config.globalProperties` (e.g. `t`) ARE available there; computeds are not.

⚠️ Storing the option OBJECT in the form has its own trap: sending it to the API
stores `[object Object]`, which reads back as an unrecognised value and
normalises to the permissive default. For a privacy setting that means an agent
pinned to the private engine silently becomes one that may use a cloud engine —
see [[a-flag-set-but-never-read-is-a-comment-not-a-guard]].
