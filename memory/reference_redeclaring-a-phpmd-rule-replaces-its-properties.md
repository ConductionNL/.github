---
name: redeclaring-a-phpmd-rule-replaces-its-properties
description: "Re-declaring a PHPMD rule in a local ruleset to add one exception replaces all of its properties with the rule's defaults (hermiq 23 findings became 156), and unless the referenced shared ruleset excludes that rule both copies run"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-phpmd
  harvested_from: d71d05d7-7669-4ca0-a605-ebc20ff2f143.md
  visibility: public
---

hermiq #926, 2026-09-19. 13 of 23 phpmd findings were `ShortVariable` on `$at`, a parameter used as a named argument (renaming it breaks callers at runtime only).

- Adding `<rule ref="rulesets/naming.xml/ShortVariable"><properties><property name="exceptions" value="at"/></properties></rule>` **reset `minimum` and the shared allowlist to the rule's defaults**: 23 findings became **156**.
- Copying the shared config's exception list plus `at` still left 13: the shared ruleset's own copy of the rule kept firing alongside the local one. PHPMD runs both.
- Working form (the file already did this for `StaticAccess`): `<exclude name="ShortVariable"/>` inside the `<rule ref="<shared ruleset>">`, then re-declare the rule with the FULL property set copied from the shared config plus the new exception. 23 -> 10.
- Proven configured, not silenced: an injected `$zz` was still reported, `$at` was not.

🔑 A re-declared PHPMD rule is a replacement, not a merge. Exclude it from the parent and copy every property.
🔑 A silenced rule and a configured rule look identical in a green report; plant a violation to tell them apart.

Related: [[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]]
