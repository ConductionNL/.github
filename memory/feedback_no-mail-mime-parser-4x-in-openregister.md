---
name: no-mail-mime-parser-4x-in-openregister
description: Ruben 2026-09-27 - openregister stays on zbateson/mail-mime-parser 3.x; do not move it to the 4.x major
metadata:
  type: feedback
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---

openregister stays on `zbateson/mail-mime-parser` 3.x. Do not propose or merge the 4.x major.

**Why:** Ruben declined it on 2026-09-27 ("I do not want a 4.x major version"). The two high advisories that made the upgrade look urgent (CVE-2026-61815, CVE-2026-61816) are fixed within 3.x: openregister#4055 moved it to 3.0.8. The library is used in one place, `lib/Service/TextExtraction/EmlParser.php`.

**How to apply:** Dependabot #4029 (3.0.8 → 4.0.5) got `@dependabot ignore this major version`, so it should not come back. If a future 3.x advisory needs a fix, take the newest 3.x patch the way #4055 did. Related: [[a-major-version-needs-the-users-explicit-permission]].
