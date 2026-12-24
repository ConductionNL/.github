- **Controller → Service → Mapper** (strict 3-layer). Controllers NEVER call mappers directly.
- Controllers: thin (<10 lines/method). Routing + validation + response only.
- Services: ALL business logic. Stateless — no instance state between requests.
- Mappers: DB CRUD only. No business logic.
- DI: constructor injection with `private readonly`. NO `\OC::$server` or static locators.
- Entity setters: POSITIONAL args only. `$e->setName('val')` — NEVER `$e->setName(name: 'val')`.
  (`__call` passes `['name' => val]` but `setter()` uses `$args[0]`.)
- Routes: `appinfo/routes.php`. Specific routes BEFORE wildcard `{slug}` routes.
- Config: `IAppConfig` with sensitive flag for secrets. NEVER read DB directly.
- Lifecycle: schema init via repair steps (`IRepairStep`), background via job queue, events via dispatcher.
- **Spec traceability**: every class and public method MUST have `@spec` PHPDoc tag(s) linking to
  the OpenSpec change that caused it: `@spec openspec/changes/{name}/tasks.md#task-N`.
  Multiple `@spec` tags allowed (code touched by multiple changes). File-level `@spec` in header docblock.
  This enables: code → docblock → spec traceability alongside code → git blame → commit → issue → spec.
  - **Intentional exclusion**: a class or public method that is deliberately out of spec scope MUST
    carry `@spec exclude <reason>` instead of a change link — e.g. `@spec exclude debug-only endpoint, never shipped`.
    The reason is REQUIRED. This satisfies the traceability mandate (the unit is accounted for) while
    declaring, in-code and auditably, that no OpenSpec change governs it. Use it for debug/experimental
    endpoints, deprecated methods awaiting removal, vendor shims, and framework boilerplate (constructors,
    getters, dispatch-only listeners) where a spec REQ would be noise. A bare `@spec exclude` with no reason
    is invalid. `SpecTagSniff` honors `@spec exclude` by virtue of presence-checking (any `@spec` tag
    satisfies it). `opsx-coverage-scan` records excluded units in its `excluded` bucket (with the reason)
    and keeps them out of the coverage gaps (buckets 1/2a/2b). The file-glob `.opsx-ignore` is the
    out-of-band counterpart for whole files/dirs (generated code, vendored trees); prefer `@spec exclude`
    when the reason belongs next to one method.
