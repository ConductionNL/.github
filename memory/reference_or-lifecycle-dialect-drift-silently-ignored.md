---
name: or-lifecycle-dialect-drift-silently-ignored
description: "x-openregister-lifecycle annotations using initialState/states/default instead of the canonical `initial` are SILENTLY IGNORED — the status workflow never applies (orphaned-capability class)"
metadata:
  node_type: memory
  type: reference
  originSessionId: a1ecb193-0805-4664-92de-b64c1078e13f
  hub: or-gotchas
  visibility: public
---

OR's `LifecycleAnnotationValidator` requires the key **`initial`**. Schemas that instead declare a bespoke dialect — `initialState` + `states`, or `default` — fail validation and OR logs:

```
x-openregister-lifecycle annotation on schema "X" is invalid and was ignored
(no status workflow applied): x-openregister-lifecycle is missing required key "initial".
```

**"and was ignored" is the danger**: the annotation is present, the spec looks done, tests pass — but **no status workflow is ever applied**. Textbook [[orphaned-capability-defect-class]]: implemented-looking, 100% dead.

Two dialects seen drifting from canonical:
- `{field, initialState, states, transitions}` — shillinq (`Administration`, `Appointment`, booking templates), docudesk (`Signing Request`), scholiq (`LearnerProfile`)
- `{field, default, transitions}` — scholiq (`Enrolment`, `Regulation`, `Attestation`, …)
- `{transitions}` only — procest (`Complaint`); `{field, transitions}` — decidesk (`PublicConsultation`)

Canonical = `{field, initial, transitions}` (see `LifecycleAnnotationValidator` + the scholiq#68 fixes, which converted `default`→`initial`).

## 🔥 Do NOT sweep the local checkouts — they are STALE
A fleet sweep over `apps-extra/*/lib/Settings` reported **275** offenders; that number is **inflated garbage**. Local checkouts run 40–80 commits behind (scholiq was 80 behind on `chore/ncvue-beta190`), so already-merged fixes are missing locally. Same file on `origin/development` showed **2**, not 6.

**Always sweep `git show origin/development:<path>`, never the working tree.** See [[stale-local-checkouts-fake-wip]].

Detector (run per app against development):
```bash
git show origin/development:lib/Settings/<register>.json | python3 -c "
import json,sys
d=json.load(sys.stdin)
def walk(o):
    if isinstance(o,dict):
        lc=o.get('x-openregister-lifecycle')
        if isinstance(lc,dict) and 'initial' not in lc:
            print(o.get('title'), list(lc.keys()))
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(d)"
```

Related import-time silent skips found the same way: a fragment with **no `slug`** is skipped entirely (`imported schema fragment is missing a 'slug' … skipping fragment` → hrmq#84, `JurisdictionPack`), and a **JSON Schema union type** (`type: ["string","null"]`) aborts the whole schema (hermiq#104). OR accepts a single scalar type only.
