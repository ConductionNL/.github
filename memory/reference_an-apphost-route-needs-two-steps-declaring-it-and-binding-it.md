---
name: an-apphost-route-needs-two-steps-declaring-it-and-binding-it
description: "Routes::standard() DECLARES health#index/metrics#index; Bootstrap::register() BINDS them. larpinq did the first only, so both were dispatch-time 500s. The fix is never to write the controller."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-01T19:15:52.514Z
  hub: hub_release-and-branch-protection
  visibility: public
---

🔴🔥 **Declaring an AppHost route and binding its target are two separate steps,
and doing only the first fails at DISPATCH, not at boot.**

`\OCA\OpenRegister\AppHost\Routes::standard()` declares `health#index`,
`metrics#index`, `dashboard#catchAll` and friends. Those resolve to
`OCA\<App>\Controller\HealthController` etc — classes the leaf app deliberately
does not ship. What binds them is `AppHost\Bootstrap::register()`, whose
`aliasControllerUnlessLeafDefinesIt()` registers OpenRegister's
`GenericHealthController` / `GenericMetricsController` under those leaf FQCNs.

larpinq called `Routes::standard()` and never called `Bootstrap::register()`, so
`/api/health` and `/api/metrics` were dispatch-time 500s. Fixed 2026-09-01
(larpinq#665).

🔑 **BOTH of these are required. The call alone does nothing:**

```php
if (class_exists('OCA\OpenRegister\AppHost\Bootstrap') === true) {
    try { Bootstrap::register($context, self::APP_ID, ['namespace' => 'OCA\\Larpinq']); }
    catch (\Throwable) { /* degraded, not fatal */ }
}
```
…plus an **`observability` block in `src/manifest.json`**. `register()` does
`if ($observability === false) { return; }` **before** the health/metrics
aliases, so with no block the call returns early and binds nothing. Keep the
`class_exists` guard in the same method: psalm relies on it and does not carry
the narrowing across a call.

🔴 **NEVER "fix" this by writing the controller.** `aliasControllerUnlessLeafDefinesIt`
does `if (class_exists($leafClass)) return;` — a leaf controller **SUPPRESSES**
the generic. Adding one replaces a shared, manifest-driven engine with a
hand-maintained copy. decidiq ships its own only because it needs a custom
REQ-API-004 body shape; that is an override, not the pattern.

**SECOND OCCURRENCE, 2026-09-01 (larpinq).** This rule was already written here
and I broke it anyway. gate-14 said `controller-class-not-found` for
`health#index` and `metrics#index`, so I ported pipelinq's two controllers into
larpinq (PR #667). Both endpoints were **already working**: `Routes::standard()`
runs on any instance with OpenRegister, and the AppHost aliases the generics
onto larpinq's FQCNs. Writing the leaf classes would have SUPPRESSED two working
endpoints and replaced them with copies that degrade whenever the engine is not
resolvable. #666 had it right, and removed the two routes from the
OpenRegister-ABSENT fallback list instead, which is the only place they dangled.

🔑 **A gate naming a missing controller is not an instruction to write one. Probe
the endpoint first** — `curl -u admin:admin http://localhost:8080/apps/<app>/api/health`
answering 200 `application/json` means the generic is aliased and there is
nothing to write. The finding is then about the fallback path only.


⚠️ **There are at least three valid wirings, so LOOK before diagnosing:**
`Bootstrap::register()` (keepiq, dossiq — dossiq's lives in
`lib/AppInfo/Registrar/AppHostRegistrar.php`, not `Application.php`), a
hand-rolled string alias to the same generics (shillinq, planninq), or a real
leaf controller (decidiq, portaliq, filinq). Only "none of the three" is a bug.

🔑 **gate-14 already knows about this** and exempts any repo where ONE file under
`lib/` contains BOTH `AppHost\Bootstrap` and `Bootstrap::register(`. So a
gate-14 `controller-class-not-found` on these routes means the app is missing
the wiring, not the class. gate-30 then reads correctly too: "NOT APPLICABLE —
routed here but their controller class is not in this repository".

🔴🔥 **I got this wrong twice by assuming instead of measuring**, and asked the
user to approve porting decidiq's controllers to four apps. Measured, only ONE
of the four failed gate-14: keepiq and dossiq PASS, shillinq aliases them
itself. Porting to the other three would have suppressed a working engine. See
[[a-gate-finding-is-a-question-not-an-instruction]] and
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

⚠️ A `Routes::standard` grep also matches a COMMENT saying "mirrors
`Routes::standard()`'s routing" — that is how zaakafhandelapp looked like a
fifth victim while gate-14 passed on it. See [[grep-for-a-setting-matched-the-comment-about-it]].

🔑 Verify locally, do not wait for CI: `bash ../.github/hydra-gates/scripts/run-hydra-gates.sh`
from the app dir prints a `[gate-N] name: PASS|FAIL` line per gate (~10 min).

## ⚠️ `Bootstrap::register()` takes MORE than the controllers — scope it

🔴🔥 **`registerServices()` claims `<serviceNs>\SettingsService` UNCONDITIONALLY.**
There is NO `unlessLeafDefinesIt` guard on the service plane, only on the
controllers. Adding the bare call to larpinq replaced its own SettingsService
with the AppHost generic, and `Repair\InitializeRegister::__construct()`, which
type-hints the leaf class, died with a TypeError at **app-enable** time — all
six PHPUnit cells plus Newman red, from a change that looked controller-only.

🔑 Scope the call to what you actually want:

```php
Bootstrap::register($context, self::APP_ID, [
    'namespace'        => 'OCA\Larpinq',
    'serviceNamespace' => 'OCA\Larpinq\AppHost\Service',  // park the 3 service ids
    'deepLinks'        => false,                             // leaf registers its own listener
]);
```

The generic health/metrics controllers do NOT read those service ids — their
factories take `IRequest` plus OpenRegister's own observability collaborators —
so parking them costs nothing. keepiq instead re-registers its overrides AFTER
the call ("ORDER MATTERS: a `registerService()` for an id the engine already
aliased only wins when it runs after that call").

🔑 **Check every namespace it claims before calling it**: `<serviceNs>\SettingsService`,
`ActionAuthService`, `RegisterConfigResolver`; `<repairNs>\InitializeSettings`,
`InitializeActions`; `<settingsNs>\AdminSettings`; `<sectionsNs>\SettingsSection`;
`<listenerNs>\DeepLinkRegistrationListener`. Only the **controller** aliases are
leaf-guarded.

⚠️ **Touching a file that was never formatter-clean fails a diff-scoped format
gate.** larpinq's `src/manifest.json` never passed prettier; adding 10 lines to
it made `Frontend Check (format)` fail on a change that had nothing to do with
formatting. Reformat as its OWN commit and prove `json.load(a) == json.load(b)`.
Related: [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]].

## 🔴🔥 gate-14's exemption is a GREP, so a refactor can silently revoke it

The exemption fires only when the non-comment code of ONE file under `lib/`
contains BOTH `Bootstrap::register[[:space:]]*\(` **and** `AppHost\\+Bootstrap`.

So this passes:

```php
use OCA\OpenRegister\AppHost\Bootstrap;
Bootstrap::register($context, Application::APP_ID, self::OPTIONS);
```

…and this, which is IDENTICAL to PHP, does not:

```php
$bootstrap = self::BOOTSTRAP;          // 'OCA\OpenRegister\AppHost\Bootstrap'
$bootstrap::register($context, ...);   // lowercase $b — no match
```

Measured on larpinq#665: gate-14 PASS with the literal call, FAIL after
extracting it behind a defaulted-FQCN parameter, with no behavioural change.

🔑 **If you need a test seam, override a protected method — do not inject the
class name.** Keep the production call site one literal statement:

```php
protected function appHostIsLoadable(): bool { return class_exists(self::BOOTSTRAP); }
protected function callAppHost(IRegistrationContext $c): void {
    Bootstrap::register($c, Application::APP_ID, self::OPTIONS);
}
```
Tests subclass and override both, which also covers the two branches that only
run in production (wired / present-but-throwing) — the coverage guard fails the
PR otherwise, since the bare unit job has no openregister to load.

The `use` import needs a psalm suppression: add
`<referencedClass name="OCA\OpenRegister\AppHost\Bootstrap"/>` beside the other
dynamically-loaded OpenRegister classes in `psalm.xml`.

⚠️ **RE-RUN THE GATE AFTER THE REFACTOR, not before.** I ran it before extracting
the method and trusted that result — which is the whole reason this took two
rounds. See [[would-the-instrument-say-the-same-thing-if-it-were-broken]].
