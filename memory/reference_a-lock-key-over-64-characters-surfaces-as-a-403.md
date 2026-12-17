---
name: a-lock-key-over-64-characters-surfaces-as-a-403
description: "Nextcloud's oc_file_locks.key is varchar(64); a longer lock path makes postgres refuse the insert and a generic controller catch turns it into a 403 that looks like RBAC"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

4 Oct 2026, openregister #4301 (upsert on a declared key): every upsert past its preconditions answered 403 in CI's Newman run. The job's postgres log said "value too long for type character varying(64)": the lock path was 106 characters. Fixed in 62cdee5abc with `openregister/upsert/<sha1>` (60 chars). The same PR's first Newman failure was a collection whose URLs had only `raw` set ("request url is empty").

**How to apply:** keep lock paths at 64 characters or fewer (hash the variable part). On a 403 with no rights reason, read the database log before the RBAC code; put the response body in Newman assertions.

Related: [[a-service-that-writes-what-its-own-schema-refuses-passes-its-unit-tests]]
