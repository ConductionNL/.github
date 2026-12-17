---
name: schema-changes-go-to-db-config-file-and-every-env
description: "A schema change is done three times: in the database via the schema API, in lib/Settings/<app>_register.json, and on every hosted env via its API; the database leads except for human-readable titles"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: prompts-2026-01.md
  visibility: public
---

Ruben repeated this through 2026-01-18 to 2026-01-28 while tuning softwarecatalog schemas:

- "If you update schemas in the database then you should also update them in softwarecatalog_register.json" (2026-01-21),
  and the reverse: a config edit alone does not change the running instance (2026-01-21, 2026-01-22).
- When the two disagree, **the database is leading** (it holds the authorization changes made live),
  **except human-readable titles, where the config file leads**; titles must still end up identical in both (2026-01-22).
- Deploying means bringing the hosted env up to the local schemas through its API. Ruben, shouting on
  2026-01-22: "NO! We should update the config on the performance environment, that was the whole point of deploying."
  Never roll the target back to make the comparison match.
- Every schema carries explicit facet configuration, so facet differences between envs are schema differences: compare and update the schemas (2026-01-22).
- Compare every schema, not only the ones you just changed (2026-01-22).
- The old `*_magic` register files were removed; `lib/Settings/softwarecatalog_register.json` is the only config (2026-01-15, 2026-01-27).
- A schema change also needs the magic table updated (columns added, no-longer-required columns made nullable, indexes checked) and the schema version raised so installs pick it up (2026-01-18, 2026-01-20).

**Why:** three copies of one schema drift apart silently; the symptom shows up as a missing facet or a 400 on one env only.
**How to apply:** after any schema edit, diff the database schema, the config file and each hosted env, and report all three.

Related: [[swc-register-changes-need-forced-import]], [[softwarecatalogus-hosted-envs-2026-01]]
