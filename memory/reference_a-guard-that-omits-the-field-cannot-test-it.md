---
name: a-guard-that-omits-the-field-cannot-test-it
description: "A 'rejects missing X' test passes whichever key the code reads — it cannot detect a renamed wire field; the positive control must SUPPLY a conformant payload"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-15T23:00:06.625Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

Found 2026-08-15/16 in openconnector's ZGW Notificaties connector.

## 🔴🔥🔥🔥 THE STATUTORY WIRE NAMES WERE RENAMED TO ENGLISH AND NOTHING SAW IT

Two automated vocabulary-rename commits (`8be505ab`, `8bd61ad2`, authored by
"Conduction Release Bot") translated **ZGW Notificaties API wire field names**:

```
buildNotificationBody() returned   kanaal -> channel, actie -> action,
                                   kenmerken -> characteristics
handleInboundNotification() read   kanaal -> channel
```

`EventService::publishNotificatiesAction()` POSTs that array **verbatim**
(`config: ['json' => $body]`, no re-mapping). So every published notification
was non-conformant, and every conformant producer's inbound notification was
rejected as malformed — with an error message that **still named `kanaal`**, the
key the code had stopped reading.

Not caught by php -l, phpstan, psalm, phpcs, eslint or CodeQL. **A wire key is a
string; no type system covers it.** Same family as
[[rename-crossing-boundaries]].

## 🔑🔥🔥 THE GUARD COULD NOT DETECT WHAT IT WAS WRITTEN TO PROTECT

`testHandleInboundNotificationRejectsMissingKanaal` **omits the key entirely**:

```php
$this->service->handleInboundNotification('abon-1', [
    'resource' => 'zaak', 'actie' => 'create', ...   // no kanaal, no channel
]);
$this->expectException(\InvalidArgumentException::class);
```

With the key absent, `$notification['kanaal']` and `$notification['channel']`
are **both** '' — so the test passes whichever one the code reads. A
negative-only guard is blind to a rename by construction.

🔑 **The discriminating test SUPPLIES a conformant payload** and asserts the
happy path. Only then does reading the wrong key turn the suite red.

## 🔑 THE INCONSISTENCY IS WHAT HID IT

`actie` survived on the inbound read while `kanaal` did not;
`hoofdObject`/`aanmaakdatum` survived in the return array. **A half-Dutch shape
looks deliberate** — it reads as "these ones are exempt", so nobody re-checked.

⚠️ The spec (`openspec/specs/notificaties-api-connector/spec.md`) was **never
changed** and still documented the statutory shape. The code had drifted from
its own spec and **nothing compares the two**. Reading the spec first would have
settled it in one minute.

## The rest of the statutory surface was SOUND — measure before alarming

Raw diff counts suggested ~300 rewritten quoted keys across DSO, KISS, StUF-ZKN,
Digikoppeling, PDOK and iWmo/iJw. Measured:

- only **6** quoted keys were removed and never re-added;
- **KISS is correct** — `KissSyncService:285` maps English → Dutch outbound and
  `:431` maps back inbound, with comments warning about this exact trap;
- the other adapters are inbound parsers still reading `aanvrager`, `bijlagen`,
  `bronorganisatie`, `indieningsdatum`, `verzoekId`;
- `environment` was already English — a false positive.

🔑 **Notificaties was the only path that renamed the wire without an adapter.**
The correct pattern is: internal names English, translate at the boundary.
