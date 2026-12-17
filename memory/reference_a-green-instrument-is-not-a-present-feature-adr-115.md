---
name: a-green-instrument-is-not-a-present-feature-adr-115
description: "ADR-115 names the class where a check reports a pass it did not earn, as distinct from ADR-113's failed read rendering a plausible value"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6dd7d729-c1e7-4fb0-9e2e-ca278a033932
  modified: 2026-09-11T07:21:16.041Z
  hub: hub_ci-probe-design
  visibility: public
---

**ADR-115 exists, and it is the one to cite for "everything reports success and
the feature is absent".** `hydra/openspec/architecture/adr-115-a-green-instrument-is-not-a-present-feature.md`,
merged 2026-09-11.

⚠️ **ADR-113 is a DIFFERENT decision and I mis-cited it.** I told Ruben ADR-113
did not exist, from a stale `apps-extra/hydra` checkout that stopped at 112. It
does exist, the series runs to 115 now, and it decides that a widget leaning on
another app declares `requiredApp` and renders a set-up state rather than a
number. **Read the boundary:**

- **ADR-113** is a failed READ rendering a plausible value. A number nobody got.
- **ADR-115** is a check reporting a pass it did not earn. A pass nobody earned.

The distinguishing question for 115 is "did this check look at the thing at
all?", not "did the value come back wrong?".

Its six decisions, in short: three states not two everywhere (`NOT APPLICABLE`,
`SKIPPED (structural)`, `SKIPPED (wiring)`, only the first free); a comparison
asks first whether either side is there; read `$?` never the summary line; count
the checks and name the one that would have caught this; a guard proves it can
fail before anyone trusts it; a sweep reports applicable/ran/passed, never one
number.

🔑 The vocabulary was NOT invented for the ADR. `conduction/hydra-gates` already
shipped it after measuring the class on 2026-08-08: a true positive planted per
gate in nldesign, and all THIRTEEN accessibility gates reported PASS because
eleven glob `src/**/*.vue` and nldesign ships no `.vue` file. Read the
README section *Reading a green* before inventing a verdict word.

🔴 **Before citing any ADR, check the number against hydra on the REMOTE.** The
local `apps-extra/hydra` checkout is stale. `gh api repos/ConductionNL/hydra/contents/openspec/architecture?ref=development`.

Instances collected while writing it:
[[a-cross-app-leaf-needs-a-leaves-webpack-entry]] ·
[[two-sibling-endpoints-with-opposite-filter-grammars]] ·
[[a-value-allowlist-silently-swallows-the-new-member]] ·
[[apps-js-path-serves-the-spa-shell-with-a-200]]
