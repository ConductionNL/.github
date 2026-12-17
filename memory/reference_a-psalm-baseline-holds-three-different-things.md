---
name: a-psalm-baseline-holds-three-different-things
description: "A Psalm baseline mixes stale entries, stub/environment gaps and real bugs. Emptying it and re-running sorts them in one command; the fleet's 318 suppressions were all three at once."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-31T17:00:00.000Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Measured 2026-08-31: **318 suppressed Psalm issues** on `development` across four
fleet apps — openregister 187, versioniq 103, humaniq 22, filinq 6. Nobody had
looked inside them. They turned out to be three different things.

🔑 **The one command that sorts them:** empty the baseline, re-run Psalm, read the
output. Anything that does NOT reappear was stale. What does reappear then splits
by whether the symbol exists at runtime.

```
printf '<?xml version="1.0"?>\n<files>\n</files>\n' > psalm-baseline.xml
vendor/bin/psalm --no-cache --monochrome
```

## 1. Stale — the bug is already gone

**filinq: all six.** Three named `registerEventListener` in a file that no longer
has that method. With the baseline emptied, Psalm reported *No errors found*. The
whole file was dead weight. A baseline that suppresses nothing real still invites
the next entry instead of the next fix.

## 2. Stub / environment gaps — the code is fine, the ANALYSIS is not

An app's `vendor/` has no Nextcloud server and no `doctrine/dbal`, so Psalm reports
`UndefinedClass` / `UndefinedMethod` / `MissingDependency` against perfectly correct
code. Fleet examples: `OCA\DAV\CalDAV\CalDavBackend` (35), `CardDavBackend` (15),
`OC\Security\*`, `phpseclib3\Net\SFTP`, and humaniq's 18 on openregister's
`LifecycleGuardInterface`.

⚠️ **This can hide a genuinely scary finding.** versioniq baselined
`UndefinedMethod: Doctrine\DBAL\Schema\Table::getColumn` **in a migration** — a
migration calling a method that does not exist fatals at upgrade time. It was a stub
gap: `tests/stubs/server-internals.php` declared only `addColumn`, `setPrimaryKey`,
`addIndex`, `addUniqueIndex`. Extending the stub is the fix; the migration was right.

🔑 **A stub defined inside `eval()` is invisible to Psalm.** openregister's
`tests/stubs/DoctrineDbalStubs.php` defines `Types::DATETIME_MUTABLE` via `eval()`
so it works at RUNTIME for PHPUnit and does nothing for static analysis, and
`psalm.xml` never listed it under `<stubs>`. A Psalm-only stub file (plain
declarations, never loaded at runtime) is the shape that works — versioniq already
does this.

## 3. Real bugs

- **openregister `lib/Db/Register.php`: a `catch` that could never catch.**
  `catch (Exception $e)` with no import, inside `namespace OCA\OpenRegister\Db`,
  binds to `OCA\OpenRegister\Db\Exception`, which does not exist. Proven, not
  reasoned about:
  ```php
  namespace Demo\Sub;
  try { throw new \RuntimeException('boom'); }
  catch (Exception $e) { return 'CAUGHT'; }   // no import
  // -> NOT CAUGHT -> RuntimeException: boom
  ```
  ⚠️ `grep` for `catch (Exception` over-reports badly: `ObjectsController` (6 sites)
  and `Repair/RenameDutchColumns` (2) look identical but import `OCP\DB\Exception`,
  so theirs bind to a real class. **Psalm flagged exactly the one broken file; the
  grep was the crude instrument.**
- **A constructor parameter typed to a class that exists nowhere.**
  `SettingsService` declared a property, a parameter and two docblocks for
  `SetupHandler`. Assigned, never read: dead surface that fatals the moment anything
  supplies it.

## What removing a parameter costs

🔴🔥 **Deleting a mid-list optional parameter shifts every later POSITIONAL argument.**
I checked for this by reading the FIRST line after each `new SettingsService(` and
concluding the file used named arguments. **It used both** — five calls further down
the same file are positional. CI returned 13 TypeErrors, all
`Argument #14 ($appName) must be of type string, MockObject_IAppContainer given`.

🔑 Verify by POSITION, not by sampling: after the removal, `appName` is slot 14, so
check that every positional call site carries a string literal there
→ [[fixing-one-instance-of-a-defect-class]].

⚠️ **Deleting covered code fails a coverage ratchet.** openregister dropped 0.02%
because the 13 removed lines were executed by tests: the numerator falls, the
denominator does not. It is arithmetic, not a regression. Do not write a test to
offset a metric — say why and merge.

## Round 2, same day: two more real bugs from the same 187

Kept digging after the first pass. `TooFewArguments` and `InvalidThrow` are the
categories worth reading first: both describe calls that fail at RUNTIME.

- **A fallback that could never run.** `PollLinkService` did
  `lastInsertId('oc_polls_polls_id_seq')` and, on `0`, fell back to
  `lastInsertId()` with no argument. `OCP\IDBConnection::lastInsertId(string $table)`
  takes a **required** argument, so the fallback raised `ArgumentCountError` on
  exactly the drivers it was written for, and the enclosing `catch (Throwable)`
  reported it as *"Failed to create poll"* — blaming the insert rather than the id
  retrieval. ⚠️ Of five `lastInsertId` call sites, one other also passes no
  argument and is FINE, because it is on a DBAL `Connection` (optional there) not
  `IDBConnection`. Check the receiver's type, not the call shape.
- **A getter declared twice in an entity docblock.**
  ```
  @method string|null getToken()
  @method void getToken(?string $token)   <- copy-paste of the setter
  @method void setToken(?string $token)
  ```
  Psalm binds to the SECOND declaration, so two correct `$row->getToken()` calls
  read as *Too few arguments*. Nextcloud entities are all `@method` magic, so a
  slip here is invisible to PHP and misleads Psalm and every IDE.

🔑 **Find it with `@method\s+[^\s(]+\s+get\w*\s*\(\s*[^)\s]`** — a getter declared
WITH a parameter. ⚠️ Writing `\S` instead of `[^)\s]` matches the closing paren and
returns every getter in the repo; that false sweep printed 72KB before I noticed →
[[grep-for-a-setting-matched-the-comment-about-it]]. Swept all of `lib/Db`: exactly
one instance.

## Score for the whole sweep

318 → 300 suppressions across the fleet, and the point was never the number:
**four real defects** (unreachable `catch`, dead constructor parameter, impossible
`lastInsertId` fallback, duplicated getter) plus one stub gap that had been masking
whether a migration was correct. filinq's baseline went to zero because all six
entries were stale. humaniq's 22 were examined and **kept**: 18 cross-app, 4 a Psalm
limitation on auto-vivification through a reference, verified with a standalone
snippet. The remaining 300 are environmental or strictness noise.

## Round 3: a `@psalm-suppress` that asserted a false premise

The sharpest one yet, because the code told you the answer and it was wrong:

```php
// @psalm-suppress UndefinedPropertyAssignment LLPhant dynamic properties
$config->temperature = 0.7;
```

**LLPhant does not use dynamic properties.** `OpenAIConfig` has no `temperature`
property and neither does its parent `AIConfig`; the library reads
`$config->modelOptions` (`OpenAIChat.php:89`) and sends that as the API arguments
(`:368`). `OpenAIConfig`'s own docblock lists `temperature` inside the **ModelOptions
array shape**, not among its properties.

So four assignments created dynamic properties nothing ever read: **an agent
temperature configured in the UI never reached the model.** A fifth,
`$config->organizationId`, had nowhere to go at all — LLPhant has no organization
support of any kind — so it was removed rather than relocated.

🔑 **A suppression carries a CLAIM, and the claim is checkable.** "LLPhant dynamic
properties" was falsifiable in one grep of `vendor/`. Whoever wrote it inferred the
library's design from the warning instead of reading the library. Treat the
justification on a suppression as a hypothesis, not as documentation
→ [[a-gate-finding-is-a-question-not-an-instruction]].

⚠️ PHP 8.2 deprecated dynamic property creation, so this was also on a path to
emitting deprecations and then failing outright.

⚠️ New inline comments must start with a **capital letter** or phpcs fails the run;
opening one on an identifier (`modelOptions`, `organizationId`) costs a red CI cycle.
