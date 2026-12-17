---
name: a-single-word-title-hides-a-slug-mismatch
description: OpenRegister matches the schema URL segment against lower(slug) — it does NOT slugify — so a PascalCase title resolves only when the title is one word; every multi-word one 404s, and the single-word case makes the pattern look correct
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

**2026-08-26, learniq.** `PupilDossierTimelineView.loadAll()` requested five schemas by title and every one 404'd, so the timeline could never populate for any learner:

```js
this.fetchSchema('DossierNote',       …)   // -> 404
this.fetchSchema('BehaviourIncident', …)   // -> 404
this.fetchSchema('WellbeingCheckIn',  …)   // -> 404
this.fetchSchema('LearningPlan',      …)   // -> 404
this.fetchSchema('SupportRequest',    …)   // -> 404
```

**OpenRegister LOWERCASES the identifier and matches it against the slug — it does NOT slugify.** `SchemaMapper::findInIds()` accepts a uuid, a numeric id, or `lower(slug) = lower(:ref)`, and nothing else. The distinction is the whole bug: slugifying `DossierNote` would yield `dossier-note` and resolve, whereas lowercasing yields `dossiernote` and matches nothing. `DossierNote` → `dossiernote`, which matches nothing; the declared slug is `dossier-note`. Measured live:

```
.../objects/learniq/DossierNote        -> 404
.../objects/learniq/dossier-note       -> 200
.../objects/learniq/BehaviourIncident  -> 404
.../objects/learniq/behaviour-incident -> 200
```

🔑 **A SINGLE-WORD TITLE HIDES IT.** `Course` lowercases to `course`, which IS the slug, so it resolves; `Item` → `item` resolves. So the PascalCase pattern reads as correct everywhere it happens to be one word, and the codebase looks internally consistent while a subset of it is dead. Sweep by comparing every used identifier against its declared slug (`slug != name.lower()`), not by eye.

⚠️ **The API answers 404, which a caller easily reads as "no such record".** Both mean "nothing here" to a `try/catch`. Only a list endpoint distinguishes them: an empty collection is `200` + `[]`, so a **404 on a LIST is always a resolution failure**, never absence — see [[a-catch-that-returns-the-legitimate-value-hides-the-bug]].

## The same bug had already been found and fixed once

`ExamCaseDossierView` carried a detailed warning with the same live measurements, from when `ExemptionCase` hit this. The fix there did not generalise, and nothing swept for other instances — so the identical defect sat in the one view nobody had reached. **When a fix's comment explains a class of bug, sweep for the class.**

## 🔴 I mis-attributed this twice before finding it

The e2e failure was reported as `DossierNote fetch failed: 404`. I blamed:

1. **A missing shard table.** `oc_openregister_table_14_20` genuinely does not exist — but all its occurrences are at seed time in a CLI context (`url: "--"`), **never during the test window**. I noticed that and reasoned from it anyway.
2. **The register being absent.** `[RegisterMapper] Register does not exist … identifier=learniq` is real, also seed-time, also not the cause. I filed a whole issue on it.

🔑 **I anchored on log evidence I already had instead of asking the endpoint.** The true cause took one `curl` loop over `{Title, slug}` pairs. Evidence in hand is not evidence about the question — when a request fails, **make the request** before theorising about the environment that serves it.

Fixed in learniq#622. Related: [[a-hash-url-in-a-history-mode-spa-lands-on-the-index]], [[display-string-is-not-the-stored-value]], [[a-url-placeholder-name-is-a-binding-key]]


## ✅ Fixed fleet-wide 2026-08-26 (learniq#624)

All 16 real call sites corrected across five custom views — PupilDossierTimelineView (6), PortfolioBuilder (4), PortfolioReviewView (3), GroupPlanSubgroupLearnerContext (2), CourseBuilder (1). E2E green on the merge; the pupil-dossier spec that had been red on `development` passes.

🔑 **THE FIRST GUARD I WROTE PASSED ON THE BROKEN CODE.** It scanned `api/objects/learniq/<literal>` URLs — but every broken call reaches a helper whose URL is `api/objects/learniq/${schema}`, so the identifier is an ARGUMENT and never appears in a URL literal. **A check aimed at the wrong population reports the same thing whether or not the bug is present.** The shipped guard (`tests/unit-js/openregisterSchemaRefs.test.mjs`) scans `fetch*(` arguments and `schema:` values instead, and was mutation-checked: reverting the fixes makes it name all 16.

⚠️ Twelve OTHER references pass by coincidence (`Course`, `Item`, `Cohort`, `Assignment`, `Rubric`, `Submission`, `Portfolio`, `Enrolment`, `Assessment`, `Application`, `Leaderboard`, `Lesson`). They are correct only while their titles stay one word — a rename to a two-word title breaks them silently. The guard covers them.
