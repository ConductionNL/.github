---
name: portaliq-scope-check-cast-a-list-field-to-array
description: "portaliq compared a scope field as a string, so a list-valued scope field (children, guardian refs) cast to 'Array' and every row OpenRegister correctly returned was dropped; fixed in portaliq #750"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

2026-09-27: `PortalObjectReader::verifyScope` and `PortalObjectWriter::fetchOwnedObject` compared `(string)($row[$scopeField] ?? '')` with the scope value. A list-valued field casts to `"Array"` and never matches. OpenRegister had already filtered with "contains" (`MagicSearchHandler::applyJsonArrayFilter`), so the right rows came back and portaliq's own per-row re-check threw them away: learniq submissions and children lists were empty in the portal, with no error.

Fix portaliq #750 (trait `lib/Service/PortalScopeMatch.php`): a list matches when one string/int element equals the value; other shapes fail closed; an empty scope value matches nothing. Update writes a matched list back unchanged; create stamps `[subjectRef]` when the schema types the field as an array.

**How to apply:** whenever a scope or ownership field may be an array, never compare via a string cast; test with a list-valued fixture.
