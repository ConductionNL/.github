---
name: retrofit-pipeline
description: Three-skill flow for bringing legacy apps under ADR-003's @spec convention via ghost changes; procest is the current testbed
originSessionId: 1b931f16-8048-4cd6-a0ba-aa737a948406
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
**Annotation convention** (from [ADR-003 §Spec traceability](hydra/openspec/architecture/adr-003-backend.md) + hydra-gate-spdx):

```php
/**
 * ...
 * @spec openspec/changes/{change-name}/tasks.md#task-N
 */
```

One `@spec` tag per task — in the file docblock (union of all tasks the file touches) and in each method's docblock (just the tasks that method implements). `@implements` is NOT part of the convention (earlier memory incorrectly said it was).

**Why retrofit:** Apps built via `/opsx-apply` emit annotations as the builder writes code. Legacy apps have none. `/opsx-verify`'s "grep-able REQ ↔ code link" depends on the tags existing.

**Ghost changes** make the convention work for legacy code that was never written against a change:

- `/opsx-annotate` creates one ghost change per run (`retrofit-annotate-{app}-{YYYY-MM-DD}`) with empty spec delta + one task per Bucket 1 REQ.
- `/opsx-reverse-spec` creates one ghost change per cluster (`retrofit-{capability-or-cluster}-{YYYY-MM-DD}`) with a spec delta (new REQs) + tasks + annotations.

Both are archived at end of run; `@spec` is a textual reference so path stays valid.

**How to apply** — three skills, in order:

1. `/opsx-coverage-scan {app}` — audit only. Writes `openspec/coverage-report.md` + `.json` sidecar. Buckets: annotated, plumbing, 1 (REQ matched), 2a (existing cap, no REQ), 2b (no cap owner), 3a (REQ broken), 3b (REQ never built), 4 (ADR findings).
2. `/opsx-annotate {app}` — mechanical pass on Bucket 1. Single ghost change, annotation-only PR, updates `.git-blame-ignore-revs`. Idempotent per day (ghost change name includes date).
3. `/opsx-reverse-spec {app} --extend <cap>` or `--cluster <name>` — judgment pass on Bucket 2. One cluster per run (cap at 5 REQs). Creates ghost change with spec delta, syncs to Specter via `sync_spec_content.py`, archives.

Full playbook: `.github/docs/claude/retrofit.md`.

**Retrofit cohort flags** in spec.md frontmatter (read by `sync_spec_content.py` → `app_specs` table):
- `retrofit: true` — entire spec reverse-engineered (--cluster mode)
- `retrofit_extensions: [REQ-NNN, ...]` — original spec extended with retrofit REQs (--extend mode)

Filterable in dashboards via `/tender-status --retrofit-only` and `/readiness-report --retrofit-only`.

**Specter migration** (prereq, idempotent):
```bash
python3 concurrentie-analyse/scripts/migrate_app_specs_retrofit.py
```
Adds `retrofit BOOLEAN`, `retrofit_extensions JSONB`, `spec_hash TEXT` to `app_specs`.

**Pilot status (2026-04-20):** Skills redesigned from scratch (prior iteration used `@implements` invented tag + `@spec capability#REQ-ID` wrong format). `procest` queued as testbed. Roll-out order updated: procest → pipelinq → opencatalogi → openregister → docudesk → openconnector → nldesign → mydash → softwarecatalog → larpingapp → zaakafhandelapp → decidesk (specs live on `beta`, needs branch alignment). Python ExApps (openklant/openzaak/opentalk/valtimo/n8n-nextcloud) deferred.

**Known gaps:**
- Resumability — no mid-scan checkpointing. Large apps may need chunked annotation.
- Repo labels — skills bootstrap `retrofit` + `annotation-only` labels on first run via `gh label create`.
- Branch alignment — skills use `coverage-report.json.branch` as source of truth; decidesk specs on `beta` require scanning from that branch.
