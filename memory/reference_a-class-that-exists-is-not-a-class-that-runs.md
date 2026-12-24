---
name: a-class-that-exists-is-not-a-class-that-runs
description: "ImportFlowRegister was fully written and named ZERO times in info.xml, so the flows register never appeared — and the ADR that exists to prevent this checks only the half that complied."
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-27T07:27:50.963Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`OCA\OpenRegister\Repair\ImportFlowRegister` was complete — constructor, version
gate, error handling, a docblock explaining it exists so "a flow can live in
OpenRegister itself". It appeared **zero times in `appinfo/info.xml`**: not in
`<post-migration>`, not in `<install>`. Nextcloud never invoked it, so the
`flows` register never existed on any instance. Found 2026-08-27 (openregister
#2903 / #2910).

## The half nobody checks

ADR-005 Rule 1 says: *"Any new OR-owned register descriptor MUST be accompanied
by a `lib/Repair/` step that imports it. Shipping the JSON alone does nothing at
runtime."* Its Consequences even name the cost — *"silently never appears — a
recurring author error this ADR exists to prevent."*

🔑 **The class complied with the rule. The REGISTRATION did not, and the rule
does not mention registration at all.** A reviewer checking "is there a Repair
step for this descriptor?" gets a yes and moves on.

The same shape recurs anywhere a declaration file is the real switch: `<command>`
in info.xml, `<job>` in info.xml, route entries, service registrations,
`DOMAIN_COLLECTIONS` in a Newman runner. **Grepping for the class finds the
class. Only the declaration file decides whether it runs.**

## What made it visible

Nothing did, for months. The only symptoms were two e2e suites dying in
`beforeAll` on `registers slug=flows` — which reads like a broken test — and an
`occ upgrade` reporting complete success over an instance missing 8 of 15
declared registers.

It surfaced only once an inventory enumerated **declaring apps** rather than
resolved registers. The correlation was then exact and named the cause in one
line:

| | |
|---|---|
| descriptor with a **registered** importer | present |
| descriptor with **no** importer | absent |

`flows` was the single row that broke the pattern — an importer class with no
registration. 🔑 **The outlier in a clean correlation IS the diagnosis.**

## The rule

> Never conclude "the step exists, so it runs." Grep the DECLARATION file for
> the class name and compare a COUNT. `grep -c ImportFlowRegister info.xml` → 0
> was the whole investigation.

A one-line gate — every `lib/Repair/Import*.php` class must be named in
`info.xml` — would have caught it at PR time. It does not exist.

Related: [no-engine](reference_a-schema-without-an-engine-is-not-a-migration-target.md) ·
[instrument-if-broken](reference_would-the-instrument-say-the-same-thing-if-it-were-broken.md) ·
[patterns.md](patterns.md) (job-rename orphans `oc_jobs`)
