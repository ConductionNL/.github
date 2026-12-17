---
name: a-wrong-typed-fragment-key-500s-the-import-and-every-fragment-schema-vanishes
description: "A register.d fragment value of the wrong type throws a TypeError that Schema::hydrate()'s catch (Exception) cannot catch, so settings load 500s and every fragment schema is missing"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

About 20 Sep 2026, dossiq: `register.d/63-aanvullingsverzoek.json` set `searchable` to an array, hitting `Schema::setSearchable(bool)`. `POST /apps/dossiq/api/settings/load` returned 500 (curl control: `searchable:true` gives 201, an array 500) and fell back to the monolith-only importer.

- 47 fragment schemas never reached the register. The resulting 404s (`brpPerson`, `informatieobject`) were wrongly written off as "specs seed schemas the app does not declare".
- The setup wizard hung on step 4 and its modal became the whole accessibility tree of every page: about 55 e2e timeouts.

**How to apply:** on a mass schema 404 after an import, check the settings-load response first. `catch (\Exception)` does not catch `\Error`.

Related: [[a-schema-fragment-without-a-slug-is-rejected-and-the-reimport-says-success]]
