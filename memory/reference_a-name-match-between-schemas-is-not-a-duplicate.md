---
name: a-name-match-between-schemas-is-not-a-duplicate
description: "Auditing dossiq for duplicated concepts by NAME over-claimed twice; comparing the entity's columns to the schema's properties rejected 8 of 11 clusters"
metadata:
  node_type: memory
  type: project
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-10T11:09:51.338Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

Auditing dossiq's 81 schemas against OpenRegister's entities, I published
"42 schemas in 11 clusters duplicate a platform abstraction". Wrong, twice.

**Comparing COLUMNS to PROPERTIES instead of concept names to concept names
rejected eight of the eleven rows.** Only `caseTask` survived field-level
verification clean.

| Claimed | Actually | Why the name lied |
|---|---|---|
| `abonnement` → `NotificationSubscription` | stays | ZGW Notificaties API: `callbackUrl`, `auth`, `kanalen`. OR's is `userId`+`registerId`+`schemaId` |
| `aiAuditEntry` → `AuditTrail` | stays | logs AI suggestions a user **rejected**, which changed no object |
| `mapLayer`/`wmsLayer` → `MapLink` | stays | basemap config (`url`, `srs`, `minZoom`); `MapLink` is a pin (`lat`, `lng`) |
| `caseShare` → `FederatedShare` | stays | password-protected public link with `failedAttempts`/`lockedUntil` |
| `usageRights` → `DataAccessProfile` | reclassified | ZGW `gebruiksrechten`, document metadata, not access control |
| `caseFederatedShare` → `FederatedShare` | rejected | 1 of 11 properties finds a column |
| `case-location` → `MapLink` | rejected | BAG/BRK identifiers and provenance have no home |

**The method that works:** open the entity file, list its columns, compare to
the schema's properties one by one. `grep -oE "addType\(fieldName: '[a-zA-Z]+'" lib/Db/X.php`
gets the columns in one line.

**Two traps inside the method.** A name-level diff scores `tenant` at 2 of 9
and the truth is 8 of 9 once renames are allowed (`displayName`→`name`,
`kvkNumber`→`kvk`, `activatedAt`→`provisionedAt`), so a low score is not
proof of difference either. And a cluster can be genuinely duplicated while
its *satellites* are not: `tenant` maps, five of its six satellites have
nowhere to go.

**What to publish instead of a total.** A confidence grade per row:
field-verified / owned elsewhere / mechanics only / rejected. A headline
number hides that one row is clean and another is partial, and those are not
the same kind of finished.

See [[every-defect-i-hit-today-reported-success]] for the wider
pattern this belongs to.
