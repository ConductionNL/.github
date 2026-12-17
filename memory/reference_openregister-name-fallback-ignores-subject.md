---
name: openregister-name-fallback-ignores-subject
description: "OpenRegister derives @self.name from name/naam/title/titel only, so a schema whose label is `subject` (pipelinq crmTask) shows its uuid in headings, activity and notifications until it declares objectNameField; relation values resolve only inside a {{ }} template"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Seen 2026-10-10 on pipelinq: task pages had the heading "Task" and activity read "Task <uuid> updated". crmTask had no `objectNameField`, and OpenRegister's name fallback looks at `name`, `naam`, `title`, `titel` only, never `subject`, so `@self.name` stayed the uuid.

- Fix: declare `objectNameField` on the schema (pipelinq #2376). Existing objects only get the name on their next save; pipelinq backfilled them with a repair step writing inside `runAsSystem()` so no "Task changed" notifications went out (#2385).
- To name an object after a related object, use a template: `objectNameField: "{{ product }}"`. `MetadataHydrationHandler` resolves relation values only inside templates (`processTwigLikeTemplate` calls `resolveRelationValue`); a bare field name gives the uuid.
- Contact display names in pipelinq come from `name`, not `title`; a handler reading `title` produced "Lead created: " with an empty name.

**How to apply:** for every new schema whose human label is not name/title, set `objectNameField` up front.

Related: [[openregister-translatable-properties-are-language-maps]] [[or-system-operation-context]]
