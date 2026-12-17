---
name: a-format-example-in-a-docblock-is-scanned-as-a-real-citation
description: "gate-46 failed on openregister development itself for months; 6 of its 15 findings were TAG CONVENTION examples using placeholder text, and the vendored gate could not see any of it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3c98978c-1e81-4e0d-b0d4-ee3091decb66
  modified: 2026-09-10T08:53:11.921Z
  hub: hub_gates-detection-logic
  visibility: public
---

# A format example in a docblock is scanned as a real citation

`gate-46 spec-anchor-existence` was failing on openregister **`development`
itself** — not on a PR, on the branch — with 15 unresolved findings from 14
distinct targets, the **same count on every run**. Every PR inherited a red gate
it did not cause, which is exactly how a gate stops being read.

Three causes, none of them a missing spec.

## 1. Six of the fifteen were EXAMPLES, not citations

Every `tests/e2e/spec-coverage/*.spec.ts` opens with:

```
 * TAG CONVENTION: each test carries
 *   @e2e openspec/specs/entity-management-modals/spec.md#<scenario-slug>
```

That is documentation of the tag's SHAPE. The gate cannot tell it from a real
citation, so it resolved `#<scenario-slug>` — and `<capability>` in another file
— and reported them unresolved forever. One pattern, six findings, no bug in any
spec.

🔑 **Backticks defeat it, because the tag regex excludes them from the path:**

```python
r'@(spec|e2e)\s+(openspec/[^\s`\'"]+)'
```

So `` @e2e `openspec/...#<scenario-slug>` `` does not match at all, and it reads
better in a docblock. Prefer that over deleting the convention block — the block
is why the citations below it are consistent.

## 2. Seven citations ended in a full stop

`// @spec openspec/changes/integration-activity/tasks.md.`

The regex captures every non-space character, so the sentence-ending period
became part of the path and `tasks.md.` resolved to nothing. Three of those
targets were otherwise perfect. **A prose period inside a machine-read tag is a
broken tag.**

## 3. One anchor named a scenario that was deliberately retired

`#submit-requires-title-and-body` — the feature had moved from an in-app submit
form to a link out to the forge, so the scenario describing form validation was
replaced by *The header offers a link to the forge, not a form* and *Nothing is
submitted from the app*. The test already covered both; only the citation was
stale. → [[archiving-an-openspec-change-breaks-every-e2e-citation]]

For a citation with **no** anchor, prefer the canonical `openspec/specs/<cap>/`
over an archive path: an archive path moves again the next time the change is
re-filed. Use the archive only when there is no canonical home — a `tasks.md`
never has one.

## 🔑 The vendored gate found NONE of this

`vendor/conduction/hydra-gates/.../check_spec_anchors.py` is **older than the
copy CI runs**, and reported a clean gate. Local said 0, CI said 15.

The reproduction that worked:

```bash
curl -sL https://raw.githubusercontent.com/ConductionNL/.github/main/hydra-gates/scripts/lib/check_spec_anchors.py -o /tmp/gate.py
git ls-files -z | xargs -0 python3 /tmp/gate.py /tmp/findings.log
```

Same shape as [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]]:
**fetch the gate from `@main` before concluding a gate finding is not yours.**
Fixed in openregister#3569 — 15 findings to 0.
