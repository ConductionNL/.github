---
name: openregister-drops-undeclared-properties-on-save
description: "OpenRegister silently discards any property the schema does not declare. The write returns 200, the object comes back, the field is simply gone. Hit twice on 2026-09-01: reviews lost their author and moderation status, and a WBS task lost its phase link."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-01T11:00:00.000Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **A property the schema does not declare is DROPPED on save, silently.** The
POST returns 200, the created object comes back, and the field is simply not on it.
Nothing logs, nothing warns, no gate catches it. Found twice on 2026-09-01, in two
apps, with two very different symptoms.

## 1. stackiq: every review lost its author and its moderation status

`ReviewService` stamps `auteur` from the authenticated session and forces
`status = STATUS_PENDING`, with a long docblock explaining that a client-supplied
value is stripped and re-derived. Correct code.

`software-review` in `lib/Settings/softwarecatalogus_register.json` declared eight
properties and **neither `auteur` nor `status` was one of them**, so both were
discarded on every save.

⚠️ **Worse than an empty column.** The public RBAC read rule only matches
`status = approved`, and `ModerationService` transitions a review out of `pending`.
With `status` unstored, a review has no state to moderate: the entire moderation
path was inert.

🔑 **The MOCK register had both all along.** That is why unit tests never caught it,
and it is the cheapest check available: diff the real register's property set
against the mock's.

## 2. pipelinq: a WBS task lost its phase link

An e2e seed did `createObject(page, 'task', { phase, project, name, sequence })`.
`task` is the SERVICE task schema — `callbackPhoneNumber`, `contactMomentSummary`,
`requestId` — and declares no `phase`, `project` or `sequence`. All three vanished.

The task existed with no phase, `ProjectWbsTree`'s
`tasksFor(phase) = tasks.filter(t => t.phase === phase.id)` matched nothing, the
phase rendered "No tasks in this phase yet.", and the per-task button an e2e spec
waited on never existed. It read as a broken FEATURE.

🔑 The right schema was `projectTask`, which declares exactly those fields. **Two
schemas whose names differ by one word can mean entirely different entities.**

## How to catch it

```
# every property a service writes must be declared by the schema it writes to
grep -n "\$clean\['\|->setValue\|'phase' =>" lib/Service/<X>.php
python3 -c "import json;print(sorted(json.load(open('lib/Settings/<reg>.json'))['components']['schemas']['<slug>']['properties']))"
```

🔑 **The symptom is always a UI that renders nothing**, never an error. An em-dash
placeholder in a column, an empty-state where rows should be, a button that never
appears. Treat "this field is blank and nothing is logged" as a schema question
first → [[a-schema-with-no-writer]], [[a-union-type-silently-drops-the-whole-schema]].

## It also drops a DECLARED property whose value is an empty string

**2026-09-02, dossiq.** A projected decision-table rule was written with
`annotation: ""`. It came back with **no `annotation` key at all** — the
property is declared, the value was simply empty, and the round-trip removed it.

This broke a guard rather than data. `LhsMatrixDecisionTableMigrator` compared
the stored rules against a fresh projection to refuse overwriting a
hand-edited table, and compared them with `json_encode`. Measured against a
running instance, **all 48 rules "differed" immediately after the run that
wrote them** — so the guard refused every legitimate re-run, which reads to an
administrator as the migration being permanently stuck. A guard that fires
always is as useless as one that never fires, and looks more alarming.

🔑 **Never byte-compare what you wrote against what OpenRegister stored.**
Compare the fields that carry meaning, normalising a missing key to its empty
value. In the fix, rules were reduced to `id => [inputEntries, outputEntries]`
and `ksort`ed, so an empty annotation, a reordering and a reformat are all
non-differences.

⚠️ This is invisible to a unit test over a fake register: the fake returns what
you handed it, annotation and all. Only a live round-trip shows it.
