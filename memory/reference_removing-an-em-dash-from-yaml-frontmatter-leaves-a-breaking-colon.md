---
name: removing-an-em-dash-from-yaml-frontmatter-leaves-a-breaking-colon
description: "Replacing an em-dash with ': ' in a skill's frontmatter description ends the YAML mapping; hydra's skill-schema check catches it and also rejects the user_invocable key"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

24 Sep 2026, hydra#692: the voice-rule em-dash fix broke the YAML parse of a parity skill description. `skill-schema` caught it locally, together with the disallowed `user_invocable` key that skills in other repos use.

**How to apply:** after any voice-rule sweep of frontmatter, quote the value or use a `>-` block, and run hydra's skill-schema workflow locally before pushing.
