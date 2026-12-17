---
name: openregister-translatable-properties-are-language-maps
description: "A `translatable: true` property is stored as a language map ({\"nl\":\"...\"}) on newer rows and as a plain string on older ones; code that treats the value as a scalar sorts in two runs, leaves {{placeholders}} unfilled and shows nothing"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Measured October 2026 (dossiq case types, pipelinq tasks):
- **Mixed storage:** 11 dossiq case-type titles were plain strings and 15 were maps like `{"nl":"..."}`. `MagicSearchHandler::applySorting()` ordered on the raw column, so the API returned two separately sorted runs. Fixed in OpenRegister #4497: sort by the value a person sees (accepted request language, then register languages, default, first map value); PostgreSQL extracts with a regex, never `::jsonb`, so a plain value starting with `{` cannot break the query. #4521 made ordering case-insensitive (`LOWER()` after `CAST(... AS TEXT)` on PostgreSQL).
- **Notification text:** `crmTask.subject` is translatable, so `NotificationTemplating::interpolate()` saw a non-scalar and left "Task changed: {{subject}}" untouched (fixed in #4521).
- **Frontend:** `String([])` / a map rendered as text gives an empty or "[object Object]" cell.

**How to apply:** any new code reading a translatable property (sort, search, templates, exports, formatters) must accept both a string and a language map. Test with mixed rows, not a fresh seed where every row has the same shape.

Related: [[openregister-name-fallback-ignores-subject]]

Update 2026-10-19/20 (dossiq): the REST API renders a language map down to a string, but PHP `ObjectService::searchObjects()` / `findAll()` keep the map, so a PHP read of `name` gives `{"nl":"Publicatie"}`. That is why only the Woo statuses (stored with a map) showed raw ids in Procesanalyse while the API looked fine. A `(string)` cast of the map yields "Array" (seen in LeaverHandoverService, KpiAggregationService, RequestCatalogue, DemoCaseloadSeedDataService).
- Translatable in dossiq: caseType (title, description, purpose, subject, trigger), statusType (name, description, publicLabel, publicDescription), resultType/decisionType/documentType/roleType/complaintCategory/reusableStep (name, description), contentTemplate (name, body), obligation.title, complaint.subject.
- Read them through `LanguageMapText::textOf()/textOr()` (fallback: reader language, then Dutch, then first entry) or `TranslatedText::forReader()`, injected as a constructor collaborator with a default. A `/api/case-types/{id}/phases` endpoint returning the raw map also showed "[object Object]" in the phase board.
- A read-only PHP probe in the nextcloud container running the real loader as the user found it; the suspected causes (page limit, RBAC scope, id vs uuid) were all wrong.
