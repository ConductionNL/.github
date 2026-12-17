---
name: a-dangling-spec-anchor-usually-lives-in-an-open-change
description: "gate-46 unresolved @spec/@e2e anchors almost never mean missing spec text: the scenario exists in an open OpenSpec change and the tag points at the published spec, where a change's text only lands on archive"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-detection-logic
  originSessionId: a2e60d1a-3f96-4267-9c36-db609fd6c69e
  modified: 2026-10-16T07:55:59.003Z
  visibility: public
---

# A dangling spec anchor usually lives in an open change

**Measured 2026-10-16, dossiq.** gate-46 `spec-anchor-existence` was the last red
on `development`, with 12 unresolved targets (1 `@spec`, 11 `@e2e`). My first read
was "these scenarios were never written, fixing this means inventing product
requirement text, which is not mine to write", and I told Ruben the gate was
unfixable for that reason. **That was wrong.**

Every one of the 12 already existed, in **open** OpenSpec changes:

- 7 scenarios → `openspec/changes/woo-request-corpus-collection/specs/woo-case-type/spec.md`
- 4 scenarios → `openspec/changes/woo-requests-gather-documents-from-sources/…`
- 1 requirement → `openspec/changes/bag-client-retired/…`

The tags pointed at `openspec/specs/…`, where a change's text only appears once the
change is **archived**. So the fix is the path, twelve lines, no prose
(dossiq #3979).

🔑 **The tell, and it was already in the failing file:** `CarryBagCheckSetting.php`
cited the change on two of its three tags and only the third had drifted to the
published path. When one tag in a file resolves and its sibling does not, the
difference is the path, not the content.

**How to apply.** Before concluding a spec anchor needs new text, index every
`#### Scenario:` and `### Requirement:` under `openspec/` (changes included),
slugify the titles and look the anchor up. Only if it is absent from changes too
is text genuinely missing. Run the gate's own checker rather than the vendored one
in a clone: fetch `hydra-gates/scripts/lib/check_spec_anchors.py` from
`ConductionNL/.github`, and keep a control (break one anchor on purpose and watch
the finding come back), because a checker that always passes looks identical to a
clean repo. Related: [[the-instrument-answers-about-something-adjacent]],
[[hydra-gates-validate-manifests-against-their-own-schema-copy]].
