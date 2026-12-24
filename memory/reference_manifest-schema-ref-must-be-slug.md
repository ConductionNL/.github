---
name: manifest-schema-ref-must-be-slug
description: Manifest schema refs resolve by SLUG — multi-word PascalCase keys silently break the page at runtime
metadata:
  node_type: memory
  type: reference
  originSessionId: 0f0b25d4-0819-4c06-94ef-4d391d3bf322
  hub: hub_platform
  visibility: public
---

`src/manifest.json` pages reference a schema via `config.schema`. **OpenRegister and hydra gate-30 (`effective-manifest-crossref`) resolve that by the schema's `slug`, not by its `components.schemas` key.**

The trap: the gate lowercases the manifest ref and compares to declared slugs.
- **Single-word names coincidentally work**: key `Course` → `course` == slug `course`. ✅
- **Multi-word PascalCase silently breaks**: key `PeerReview` → `peerreview` ≠ slug `peer-review`. ❌ The page cannot resolve its schema at runtime.

Because single-word schemas mask it, an app can carry the bug for a long time and look fine. Found 2026-07-14 on scholiq: the `peer-and-self-assessment` merge shipped **6 broken pages** (PeerReviews, PeerReviewDetail, SelfAssessments, SelfAssessmentDetail, PeerFeedbackSummaries, PeerFeedbackSummaryDetail) — every one of the change's 3 new schemas was multi-word. 19 of 66 manifest refs were PascalCase; only the multi-word ones failed.

**Rule:** when adding a schema, look at its `slug` field and use THAT in the manifest (`"schema": "peer-review"`, not `"PeerReview"`). Applies to `deepLinks` too (`schemaSlug`).

**Sibling gate that bites the same PRs:** gate-28 (`schema-property-titles`) requires BOTH `title` AND `description` on every property — **including nested properties inside array/object items** (e.g. `PeerFeedbackSummary.feedbackItems[].rubricScores[].criterionId`). Missing ones render the raw technical key in the UI (`fieldsFromSchema` uses `prop.title || key`).

**Cheap check before merging any register+manifest change:**
```bash
bash <hydra>/scripts/run-hydra-gates.sh 2>&1 | grep -E 'gate-(28|30|51|52)'
```
51 = register-handler-resolution (a guard naming a class that doesn't exist makes OR's `LifecycleGuardRegistry::resolve()` THROW uncaught → hard-broken transition). 52 = orphaned-write-capability. See [[orphaned-capability-defect-class]].
