---
name: nc35-typed-ocp-interfaces-break-fakes-the-vendored-ocp-accepts
description: "On Nextcloud stable35 ISchemaWrapper returns ITable and QBMapper calls IResult::fetchAssociative, so test fakes that pass against the untyped vendored nextcloud/ocp fail in the stable35 CI cell"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

openregister, 2026-09-29: the stable35 PHPUnit cell was red on every PR from #4174 until #4177. `ISchemaWrapper::getTable()`/`createTable()` return `OCP\DB\Schema\ITable` on NC 35, so a fake returning the Doctrine table throws a TypeError; NC 35's `QBMapper` also calls `IResult::fetchAssociative()`. Locally all green because the vendored `nextcloud/ocp` has untyped signatures.

**How to apply:** reproduce with a scratch bootstrap that autoloads NC 35's `OCP\` and `OC\DB\Schema\` sources from workspace/server (35.0.1) ahead of vendor, e.g. `/home/rubenlinde/memcap-work/lq-lanes/or-aoi-tmp/nc35-bootstrap.php`.

Related: [[stub-must-mirror-the-real-class-method-surface]]
