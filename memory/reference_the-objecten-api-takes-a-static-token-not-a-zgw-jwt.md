---
name: the-objecten-api-takes-a-static-token-not-a-zgw-jwt
description: "The Objecten API (ZGW Objects API) and Objecttypen authenticate with a static Token header, not a ZGW JWT; a JWT gets 401 on every call"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

1 Oct 2026, integriq lane 25 (zgw-set-installer, #2440): the zgw-objecten source had been configured with ZGW JWT auth and would have returned 401 on every call; switched to `token` auth. The other ZGW APIs in the set (Zaken, Documenten, ...) use JWT, so one connector set mixes both.

**How to apply:** configure Objecten and Objecttypen sources with token auth; do not copy the JWT config from the Zaken or Documenten sources.
