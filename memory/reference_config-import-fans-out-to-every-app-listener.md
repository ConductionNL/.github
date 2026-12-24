---
name: config-import-fans-out-to-every-app-listener
description: "A register/config import seeds objects, which dispatch the full object lifecycle — so every installed app's listeners run. SystemOperationContext::isActive() exists to detect this and NO listener checks it."
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-04T07:29:44.767Z
  hub: or-gotchas
  visibility: public
---

2026-08-04, diagnosing why `occ maintenance:repair` / `occ upgrade` never finish
on the shared dev instance.

`InitializeSettings` → `SettingsService::loadSettings()` →
`ConfigurationService::importFromApp()` imports a payload that is TINY —
OpenCatalogi's is 1 register, 10 schemas, 12 objects, 59 KB. It still runs for
12+ minutes at **100% CPU with ~950 MB RSS and ZERO database queries**.

🔑🔥 **It is not I/O and it is not the payload. Seeding the 12 objects dispatches
the object lifecycle, and every installed app's listeners then run.** Sampled
from the log during one import:

```
87  [MagicTableHandler] Creating/updating table for register+schema
70  DocuDesk: Processing event
53  [ObjectChangeListener] Background mode - queueing extraction job
52  SoftwareCatalog: Processing event
52  ModuleComplianceSubscriber: SUBSCRIBER CALLED
```

Document text-extraction, compliance subscribers and change listeners all fire
for objects that a configuration import is merely SEEDING. With ~10 apps
installed the fan-out is multiplicative, and it is pure PHP — which is why the
process is CPU-bound with no query activity.

✅ **The lever already exists and is unused.** `importFromApp()` wraps its work in
`SystemOperationContext::run()` (ImportHandler ~576), and
`SystemOperationContext::isActive()` is a public static. Grepping every app's
`lib/Listener/` and `lib/EventListener/` for `SystemOperationContext` returns
**nothing** — no listener defers during a config import.

**Fix direction**: heavy/derived-work listeners (extraction, compliance,
indexing, notification) should early-return when `SystemOperationContext::isActive()`
— or enqueue rather than run inline. Seeding a config object is not a user
action and should not trigger document extraction. This is the "offload to a
cron job" idea, but expressed as "do not do it inline during a system import"
rather than needing new cron plumbing: several listeners ALREADY have a
background/queue path (see the ObjectChangeListener line above) and still cost
this much.

⚠️ Related but separate: the import SKIP was also broken —
[[frag-hash-version-gate-is-a-coin-flip]]. Fixing that stops unnecessary
imports; it does not make a NEEDED import cheap. Both are required.

⚠️ Also separate: debug logging in hot paths made an upgrade write 112 GB —
`isFileProperty()` (or#2320) and four MagicMapper handlers (or#2323).
