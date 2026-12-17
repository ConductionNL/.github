---
name: openregister-refused-null-in-nullable-nested-fields-until-2-1-36
description: "OpenRegister up to 2.1.35 rejected null or empty values inside nested array-item fields even when nullable, so such objects could not be re-saved; fixed in #4296; objectNameField back-fill = re-save each object unchanged"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq, about 2026-10-04. 60 learner profiles with undecided image-consent answers could not be re-saved, so a newly added `objectNameField` was never computed (and it explained an earlier "grade without a course" failure). Fixed by openregister #4296 (2.1.36+).

Back-fill pattern for a computed name: set `configuration.objectNameField: "{{ givenName }} {{ familyName }}"`, then re-save each object unchanged. learniq's `BackfillLearnerProfileNames` repair step does this with `_rbac`/`_multitenancy` false plus an app-version bump so `occ upgrade` runs it. `_validation: false` had no effect live.

Related: [[or-mdm-trust-and-repair-step-writes]]
