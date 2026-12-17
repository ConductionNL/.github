---
name: moving-code-into-a-strict-types-file-changes-its-behaviour
description: Extracting a method from a PHP file WITHOUT declare(strict_types=1) into a collaborator WITH it turns silent coercion into TypeError; green suites and phpstan miss it
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-defects-behind-green
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-07T22:23:03.111Z
  visibility: public
---

`strict_types` applies per file where the CALL is written. Moving a body out of a non-strict entity (openregister `Register.php`, `Source.php`, `Schema.php` declare none) into a new file that declares `strict_types=1` changes every setter/builtin call in it: `setOrganisation(123)` used to store `"123"`, now throws TypeError; `ucfirst(int)` on a list key throws. `hydrate()` catches only `\Exception`, so the request 500s. A trait counts too: its code runs in the trait file's mode.

Found 2026-11-07 on openregister #6657 (cloud lane A02, Register/Source slimming): full Db suite green (5,093 tests), phpstan 0 errors, independent reviewer caught it by diffing outputs across odd inputs on both trees. A01 (#6652) had avoided it by writing "No strict_types: moved out of Schema, which declares none".

**How to apply:** in every refactor brief and review of an extraction, check strict_types of source vs destination file; new collaborators of a non-strict file carry the same (absent) declaration plus that one-line comment. Never "fix" it by making a shared trait lenient (changes other users); give the entity its own body back. Pin odd-type inputs in a golden test run on the old code. Related: [[the-instrument-answers-about-something-adjacent]].
