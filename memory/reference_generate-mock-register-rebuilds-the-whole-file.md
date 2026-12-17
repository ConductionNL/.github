---
name: generate-mock-register-rebuilds-the-whole-file
description: "generate_mock_register.py rebuilds components from scratch, dropping components.schemas and downgrading info.version, so a 3-object addition became a 22,000-59,000 line diff in four learniq lanes"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

2026-09-26, learniq round 1 (filed ConductionNL/.github#793). The generator drops the `components.schemas` block the committed mock register still carries (which `check:register` needs) and downgrades `info.version` 1.1.0 to 1.0.0.

Safe recipe: generate to a throwaway `--out` path (or call `_object_for()` directly), merge only the new objects into `components.objects`, check `git diff --stat` before committing, then run `generate_mock_register.py --check --only-changed`.

The demo/mock register (`lib/Settings/learniq_mock_register.json`) is a separate preview-import path from the real `x-openregister-seed`, so demo objects for a singleton do not contradict an empty real seed.

Related: a private note (the `--keep` flag discards curated demo data)
