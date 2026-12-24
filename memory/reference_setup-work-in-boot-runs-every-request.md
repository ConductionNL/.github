---
name: setup-work-in-boot-runs-every-request
description: "ADR-076 + hydra gate 59: setup work in Application::boot() runs on EVERY request; DocuDesk's config import cost ~28% of every request because its version gate key was never written"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-30T08:24:10.795Z
  hub: hub_platform
  visibility: public
---

ADR-076 (hydra#402) + **gate 59 `unclosable-gate`**. Audited all 24 fleet apps'
`register()` and `boot()` 2026-07-30, stripping `register*()` calls and closure
bodies so only code that executes at that moment counts.

## 🔑🔥 A version gate whose key is never WRITTEN is not a gate

DocuDesk's `SettingsInitializer::initialize()` read `configuration_version` to
decide whether its OpenRegister configuration was already imported. **Nothing
ever wrote that key** — not the app, not OR — so it stayed `'0.0.0'`, the
`version_compare` never short-circuited, and the full `importFromApp()` ran
again. Called from `Application::boot()`, so **every request to the whole
instance**.

```
354 ms median with the key absent  →  255 ms with it set   (~28 % of EVERY request)
schema reads per create: 23 → 9   (ImportHandler contribution 14 → 0)
```

Fixed docudesk#351 by persisting the version **adjacent to the work it guards**,
so a later edit cannot separate them. Gate 59 catches it statically: a
gate-shaped config key read through an app-config getter with no matching setter
anywhere in the app. **Validated both ways** — fails on the pre-fix tree, passes
on the fixed one, zero across all 24 apps.

## 🔑 register() is FREE and its size does not matter

OpenRegister: **315 registration calls, 4,249-line `Application.php`, 0 ms** —
they store lazy closures. **All 92 enabled apps finish registering by ~24 ms.**
So "big Application.php = slow boot" is wrong. Eager work in `register()` is
rare fleet-wide: 13 findings, mostly `class_exists()`.

⚠️ My first two scans produced FALSE POSITIVES (decidesk "20 eager
instantiations", openbuild "23 eager resolves") — both were inside
`static fn ($c) => new X(...)` **arrow functions**, which my brace-based
stripper missed. Strip whole `register*(...)` calls, not closure bodies.

## Where per-request cost actually hides: boot()

- **docudesk** — the config import above (fixed).
- **openconnector** — invoked a repair step from `boot()`; correctly gated AND
  persisted, so free, but one cleared key from a repair step per request. Moved
  to an hourly `TimedJob` (oc#1101) per ADR-076 rule 4.
- **pipelinq** — `resolveDependencyStatuses()` → `buildAppStoreLookup()` →
  `AppFetcher::get()` iterates the **3.4 MB** appstore catalogue **per request**.
  Free on the dev instance ONLY because `has_internet_connection=false` returns
  an empty set — latent, not absent. Also computed `provideInitialState()` on API
  requests that render no UI. Both fixed (pipelinq#662).
- 16 apps do nothing flagged.

## Why apps drift here

`repair-steps` only run on `occ upgrade`. On a bind-mounted dev checkout the
version rarely changes, so the repair step never runs and the app looks broken.
The path of least resistance is to "ensure" it from `boot()` — where it
definitely runs, forever.

**ADR-076 placement rule:** install → repair step; per version → repair step with
a **persisted** gate; drift → `TimedJob` sized to the drift rate; a change →
event listener; every request → **wiring only**.

⚠️ My first draft of gate 59 landed INSIDE the runner's
`if [ $_FAILED -eq 0 ]` summary block — it would only have run when everything
else passed, and its failure would have been swallowed. A green-but-dead gate,
inside the gate meant to catch that. **Check where a new gate sits relative to
the summary.**

Related: [[or-crud-update-is-15x-a-create]],
[[or-object-create-schema-fanout-and-union-planning]].
