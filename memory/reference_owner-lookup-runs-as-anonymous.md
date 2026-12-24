---
name: owner-lookup-runs-as-anonymous
description: "A background job's owner-impersonation lookup is refused as Anonymous, because the read that finds the owner runs before the impersonation it sets up"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-16T10:41:51.730Z
  hub: evergreen-refs
  visibility: public
---

🔴🔥🔥🔥 **THE READ THAT FINDS THE OWNER RUNS BEFORE THE IMPERSONATION IT EXISTS TO SET UP — SO IT RUNS AS `Anonymous` AND IS REFUSED.**

openbuild, 2026-08-16. Every export sat at `status: queued`. The log, once you
catch a run that actually executes the job:

```
OpenBuild: owner impersonation lookup failed for object <uuid>:
  User 'Anonymous' does not have permission to 'read' objects in schema 'Export Job'
OpenBuild export: lifecycle transition "start" failed on job <uuid>: …same…
OpenBuild export failed
OpenBuild export: lifecycle transition "fail" failed on job <uuid>: …same…
```

`JobOwnerImpersonator::impersonate()` called `ObjectService::find($id)` —
RBAC-checked — to learn `getOwner()`. A `QueuedJob` has no HTTP session, so the
caller is nobody, and any schema not granting anonymous `read` refuses it.
**Chicken-and-egg, not a permission decision.**

🔑 **THE `fail` TRANSITION IS REFUSED FOR THE SAME REASON**, so the object never
even reaches `failed` — it sits at `queued` looking exactly like a job nobody
picked up. That ambiguity is the expensive part.

✅ Fix: `find($id, _rbac: false, _multitenancy: false)` for **that one read**.
Defensible because the id is not user input (the pipeline enqueued it), exactly
one field is consumed, and the result is strictly MORE restrictive — the work
then runs AS that owner with every write RBAC-checked. Failing the lookup does
not deny the write; it runs the job as Anonymous, the WEAKER identity.
Same defect hit all three call sites (ExportJobService, RuleActionDispatcher,
DocumentGenerationService).

## 🔑🔥🔥 TWO INSTRUMENT TRAPS THIS COST ME

1. **"Nothing logged" was WRONG — the job had not run in the windows I
   sampled.** `background-job:worker --once '<Class>'` prints nothing and exits
   0 when it finds no job of that class, which is identical to a clean run.
   🔑 **Mark the log line count, run, then diff** (`tail -n +N`); and confirm the
   run actually executed something ("Running job … with ID …").
2. 🔴🔥🔥🔥 **A PHPUnit MOCK CANNOT OBSERVE NAMED ARGUMENTS.** When named args
   skip intermediate positions, PHP hands the generated mock only the
   positional ones, so a `willReturnCallback` sees **its own defaults**
   (`_rbac => true`) whether or not the fix is present — the test passes on
   broken code and fails on fixed code. ✅ Use a **hand-written fake** with the
   real signature (the impersonator resolves its service duck-typed via
   `method_exists`, so a two-method fake suffices).

⚠️🔥🔥 **AND: an in-container PHPUnit run loads `OCA\<App>\` from the INSTALLED
app, wherever the test file lives.** I copied the app to
`custom_apps/zz-obtest`, prepended my own autoloader, and STILL got the
deployed class — `ReflectionClass::getFileName()` said so. So an in-container
control pair against a shared checkout is not possible; CI (which checks the
repo out AS the installed app) is the place that arm gets proven.
🔑 **`ReflectionClass::getFileName()` before believing any before/after result.**

Related: [[annotation-only-schema-change-never-deploys]] ·
[[bind-mount-app-for-testing]] · [[mutation-copy-loads-the-original-class]]
