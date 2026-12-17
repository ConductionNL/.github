---
name: learniq-example-sets-are-generated-by-python-scripts
description: "learniq example-set JSON is generated from scripts/example-sets/<set>.py; edit the Python, append new schemas and objects at the end so no uuid moves, and validate with --check"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq, 2026-10 (school portals): `scripts/example-sets/{po,mbo,training,...}.py` regenerate `profiles/*.json`; `po.py --check` validates. Add new schemas and objects at the end of the order so existing uuids stay stable. Edit the .py, never the JSON by hand.

Mapping since learniq #1740 (2026-10-05): po = De Wilgenboom, vo = Vaartveld College, mbo = Esdoornveen, training = Warmtepompacademie (before: vo Esdoornveen, mbo Vaartveld, training "Het Kompas").

Related: [[learniq-demo-dates-shift-to-the-load-week]]
