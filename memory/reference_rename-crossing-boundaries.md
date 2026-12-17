---
name: rename-crossing-boundaries
description: "A vocabulary rename silently breaks every boundary where a name is a CONTRACT — wire fields, stored keys, DB columns, routes, PSR-4, shorthand properties — and none of it fails static analysis"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-14T16:25:17.428Z
  hub: hub_blast-radius
  visibility: public
---

An identifier rename is safe only where the name is *ours*. Every place a name is
a **contract with something outside the rename's reach** it breaks silently. The
2026-08-14 Dutch→English pass hit six such boundaries across the fleet, and
**not one was caught by `php -l`, phpstan, psalm, phpcs or the unit tests.**

## The six boundaries

1. **Another organisation's API field.** openconnector's
   `KlantinteractiesClient::createCustomerContact()` POSTs its `$payload` array
   **verbatim** as the JSON body — no mapping layer — so those keys *are* the VNG
   Klantinteracties field names. Four of six were translated (`kanaal`→`channel`,
   `taal`→`language`, `plaatsgevondenOp`→`occurredOn`,
   `indicatieContactGelukt`→…) and two survived, so the payload went out half
   wire, half invention. The READ side was renamed to match, and **every miss is
   `?? ''`-defaulted, not raised** → contacts persist with empty channel, empty
   language, empty timestamp and no betrokkenen. **Check whether a payload array
   is sent verbatim before renaming its keys.**
2. **An inbound contract.** `DSOParserService::REQUIRED_FIELDS` had exactly ONE
   of six entries translated (`indieningsdatum`→`submissionDate`) → a required
   field the DSO never sends → **every** verzoek fails validation. One translated
   line among five untranslated ones is nearly invisible in review.
3. **A stored preference key.** openregister's `functie` is the `oc_preferences`
   row (appid `core`, configkey `functie`). Renaming the *read* orphans every
   value already saved — no error. Fix: read new, fall back to old.
4. **A `Db\Entity` property = a DATABASE COLUMN.** `Verwerkingsactiviteit` had 5
   properties renamed with no migration, leaving `addType(fieldName: 'naam')`
   naming a property that no longer exists and `@method setNaam(?string $name)`
   docblocks with old method names and new parameters. Symptom appeared **three
   files away** as one failing test. → [[or-gotchas]]
5. **`routes.php` `controller#method`.** Nextcloud resolves the pair at REQUEST
   time, so a renamed public method leaves a route **dead in production** while
   everything static passes. 2 dead in openregister (of 679), 3 in openconnector
   (of 187).
6. **A slug or file path.** The applier's word boundary was `[A-Za-z0-9_]`; a
   hyphen is outside it, so `bookkeeping-titel-9-jaarrekening` looked like a bare
   word. Renamed in code and tests, not on disk → 14 tests failed reporting a
   JSON **"Syntax error"**, which is what `json_decode` says when
   `file_get_contents` returned `false`.

## Two ways a renamer sees only half of a pair

- **Shorthand object properties.** A key-rewriter matches `name:`. Shorthand has
  no colon, so `const params = { postcode, huisnummer }` is invisible while the
  test's `huisnummer: '10'` is rewritten. The *variable name is the key*. Same
  bug produced `unresolved.push({ moduleUuid, standaardGemma, … })` still
  emitting the old key after its read had moved.
- **A computed and its readers.** `standaardversies()` declared, `this.standard_versions`
  read — the rename rewrote the reads, not the declaration. `.length` on
  `undefined` throws at render; no unit test covered it.

## A COLUMN map is not an IDENTIFIER map

Resolving a merge by taking `--theirs` and replaying the rename is sound — but
replay it with the **AST tool**, never with the migration map. That map holds
**column** names, which are snake_case, and for a single-token Dutch source
`camel(x) === x`, so its snake TARGET wins the lookup. Applied to PHP it
produced, in one merge:

- `$commitment_number` as a **parameter**, while callers in unconflicted files
  still passed `commitmentNumber:` — a named argument needs the parameter to
  exist by that exact name;
- `$item['task_field']` where the schema declares `taskField` — a wrong
  subscript reads as **null**, so the report just produced `-0`;
- string **VALUES** rewritten as if they were names
  (`toevoeging-bruto-investering` → `…-gross-investment`). Values are data.

**And a snake_case key is sometimes CORRECT.** A camelCase-subscript "repair"
then breaks it:

- deliberate **dual-spelling fallbacks** — `$payload['poIds'] ?? $payload['po_ids']`
  — collapse into `X ?? X`, which psalm flags as `ParadoxicalCondition` and which
  silently stops accepting the snake-spelled caller;
- an **app settings array** is not a register object: its keys come from the
  service's own allow-list (`administration_id`), and the schema merely happening
  to declare `administrationId` is a coincidence. Rewriting the reads and not the
  allow-list made a controller fall back to a default forever.

🔑 Guard any such repair on *"the schema declares the camel spelling AND NOT the
snake one"* — and even then, read every hit.

## PSR-4: `(?![A-Za-z0-9_])` excludes the `Test` suffix

`ZaakTranslator` matches, `ZaakTranslatorTest` does **not** — the `T` blocks the
lookahead. So `git mv` renames the test FILE and the class inside keeps its Dutch
name. PHPUnit prints **"Class X cannot be found"** and carries on: **103 tests
stopped running in openconnector, 3 classes in openregister, and the suite still
printed a normal-looking total.** 🔑 **The test COUNT is the tell — 2173 → 2276.**

## The checks that now exist

- `check-routes.js` — every `controller#method` names a real method.
- filename-vs-declared-class scan (beware helper classes declared first in a file).
- slug-diff over `git diff` — which hyphenated slugs the rename *changed*.
- external-payload subscript diff — which `$item['…']` / `$payload['…']` keys it removed.

🔑 **Before renaming, ask of each site: who else has to agree?** If the answer is
anything outside this repo — an API, a table, a preference store, a router, the
filesystem — the translation belongs in an **adapter**, not at the site.
