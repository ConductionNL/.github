---
name: union-merge-register-drops-modifications
description: jq union-merging a register JSON conflict silently drops MODIFICATIONS to existing schemas — only new schemas survive
metadata:
  node_type: memory
  type: reference
  originSessionId: 0f0b25d4-0819-4c06-94ef-4d391d3bf322
  hub: hub_git-safety
  visibility: public
---

Resolving a `lib/Settings/*_register.json` merge conflict by `jq`-merging the two stages **preserves new schemas and silently drops every modification to existing ones.**

The trap (I did this on openconnector 2026-07-14, lti-tool-provider-role vs a concurrent SMS-channel merge):
```bash
git show :2:…register.json > ours.json   # my branch
git show :3:…register.json > theirs.json # development
jq --slurpfile ours ours.json '
  .components.schemas += ($ours[0].components.schemas | {lti_identity_link})   # ← ONLY the new schema
  | .components.registers.<reg>.schemas = (… + ["lti_identity_link"] | unique_by(.))
' theirs.json > merged.json
```
Base = *theirs*, and I hand-picked only the **added** schema. That silently reverted my branch's **edits to existing schemas**: `status` on `lti_platform`/`lti_tool` and `resourceLinkMappings` on `lti_deployment`.

**Why it's nasty:** the PHP shipped fine. `LtiRegistrationResolverService::requireApproved()` read `getObject()['status']` on a schema with no `status` property → always `null` → never `approved` → **every LTI launch silently refused**. Tests stayed green (they mock the object). Gates 28/30/51/52 all passed — none of them cross-check "does this guard's field exist on the schema it guards". Classic [[orphaned-capability-defect-class]]: implemented, spec'd done, tests green, feature 100% dead.

**Rule:** never hand-pick keys when union-merging a register. Instead:
1. Diff *ours* vs the **merge base** (`git show :1:`) to enumerate EVERY change your branch made — added schemas AND modified properties.
2. Apply that full delta onto *theirs*, then verify each item lands: `jq '.components.schemas.<schema>.properties | keys'`.
3. After merging, grep every guard/handler your branch added for the field names it reads, and assert those fields exist in the register. A guard reading a non-existent field is the failure mode.

Related: a new schema also needs its slug in `components.registers.<reg>.schemas[]` or it imports but never attaches ([[manifest-schema-ref-must-be-slug]] covers the sibling manifest-side trap).
