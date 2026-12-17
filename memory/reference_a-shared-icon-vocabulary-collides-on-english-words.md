---
name: a-shared-icon-vocabulary-collides-on-english-words
description: "gate-60 maps a schema TITLE to an ADR-077 concept, so a word meaning different things in two domains gets the wrong icon. Adopting blindly is as wrong as ignoring; the app's own description settles it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-01T05:20:00.000Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔑 **gate-60 resolves a concept by matching a schema `title`, lowercased, against
`semantic-icons.json`.** It cannot see what the schema MEANS. So a Tier B warning is
a question: *does this app's concept match the vocabulary's concept?* Adopting all of
them is as wrong as ignoring all of them.

Worked through 2026-08-31/09-01 across the fleet: **~79 warnings, ~72 adopted, 7
refused with reasons.** The refusals are the useful part.

## The refusals, and what settled each

| app | concept | gate wanted | kept | why |
|---|---|---|---|---|
| shillinq | `location` | MapMarkerOutline | **Warehouse** | its own description: *"storage location in the warehouse hierarchy (warehouse → zone → bin)"*. Warehouse bins, not map pins. |
| dossiq | `objection` | FileAlertOutline | **Gavel** | TWO schemas titled "Objection": `objection` is the Bezwaarschrift LETTER (adopted), `objectionProceeding` is the AWB CASE with deadlines and dwangsom accrual. A gavel is right for a proceeding. |
| learniq | `order` | ClipboardListOutline | **CartOutline** | *"the payer-facing request for payment… total, currency, due date"*. A payment request, not a task list. |
| integriq | `source` | SourceBranch | **Cloud** | *"the integration counterpart for inbound or outbound data exchange… location, auth, headers"*. `SourceBranch` is a GIT icon; this is a data source. |

🔑 **Read the schema's own `description` before deciding.** Every refusal above was
settled by one sentence the app had already written about itself. Every adoption was
a case where no such sentence contradicted the vocabulary.

## The one that was the VOCABULARY's bug, not an app's

`application` sat in ADR-077's **integration** block, beside `tool`, `apps`, `module`,
`source` — so `ApplicationOutline` meant a SOFTWARE application. Four apps (stackiq,
learniq, buildiq, humaniq) have a schema titled "Application" meaning a JOB
application, and all four were told to put an app-window icon on a candidate.

⚠️ **The ADR's own remedy did not reach it.** It says a gap is closed by ADDING a
concept, but a new `job-application` key would never match: the label "Application"
always resolves to `application`. **The collision was in the key**, so the key was
removed — .github#655, nextcloud-vue#892, hydra#639.

🔑 **That file is mirrored in THREE places and says so.** `semantic-icons.json`
declares itself a mirror of `@conduction/nextcloud-vue`
`src/components/CnIcon/semanticIcons.js`, and both derive from ADR-077. Change one
and they drift. `source` was left alone by contrast: one app, so a documented WARN is
proportionate where a vocabulary change was not.

## The trap that repeats every single time

🔴🔥 **Changing an icon to one the app's `src/icons.js` does not register makes it
render NOTHING, not a fallback.** Hit in humaniq, dossiq, pipelinq, stackiq, buildiq,
hermiq and planninq — 11 icons had to be registered in the same commits. Same defect
class as [[a-renamed-app-id-silently-hid-the-buildiq-button]].

🔑 Check every target BEFORE editing:
```
grep -c "^\t<Icon>,$" src/icons.js      # registry
ls node_modules/vue-material-design-icons/<Icon>.vue   # exists upstream at all
```

⚠️ **Do not replace an icon by VALUE.** shillinq had two `CashMultiple` and two
`FileCertificateOutline`; dossiq's schema key is `Subsidie` while only its title is
"Subsidy". Locate the schema by key or by the label line directly above, and confirm
no other schema in the file carries the same icon.
