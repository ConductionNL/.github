---
name: learniq-naming-false-friends
description: "In learniq CurriculumPlan is a grading plan, LearningPlan/GroupPlan goals are free-text care goals unrelated to Competency (SLO kerndoelen), and there is no Subject schema (Competency.subjectId points at Course)"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Noted 2026-09-27 while building curriculum coverage.
- `CurriculumPlan` = grading/assessment plan (components, weights, roll-up), not a goal-coverage plan; do not reuse the name.
- `LearningPlan.goals` / `GroupPlan.goals` are free-text care-plan goals; `CompetencyFramework`/`Competency` is the taxonomy holding SLO kerndoelen.
- No Subject schema: `Competency.subjectId` points at `Course`.
- Curriculum coverage is a menu entry under Learning, not a Reports card.
