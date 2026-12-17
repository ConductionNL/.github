---
name: spec-tags-are-checked-for-existence-not-for-a-resolvable-target
description: "The @spec traceability sniff (phpcs SpecTag, gate-16) only checks that a tag exists, never that its path resolves; ~300 inherited hermiq tags point at archived openspec/changes paths, and phpcs exits 0 on the warnings"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 2de96f13-c99e-4aeb-a254-c4defcf4624e.md
  visibility: public
---

Measured on hermiq, 2026-09-24.

- `SpecTag.MissingClassSpec` / `MissingMethodSpec` are satisfied by ANY `@spec` tag; the target is not validated.
- Roughly **300 pre-existing tags** cite `openspec/changes/<name>/...` paths that no longer exist because those changes were archived. A citation that can never be followed reads exactly like one that can.
- hermiq's phpcs runs with `ignore_warnings_on_exit=1`, so missing `@spec` is advisory: 30 new unspec'd methods still exited 0. Only gate-16 makes it blocking.
- Honest options for new code with no governing spec: write a real capability spec (hermiq `openspec/specs/forge-tools/spec.md`: 5 requirements, 10 scenarios, each covered by a passing test) or use the house form `@spec exclude <reason>` (86 uses in hermiq). Never point at an unrelated spec to satisfy the sniff.

🔑 A resolvability check (does the cited path exist on the branch, and does archiving rewrite the citations?) is a candidate gate.

Related: [[orphaned-capability-defect-class]]
