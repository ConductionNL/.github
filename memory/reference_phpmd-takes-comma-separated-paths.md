---
name: phpmd-takes-comma-separated-paths
description: "phpmd's arguments are positional (<source> <format> <ruleset>) and several sources must be ONE comma-separated argument; space-separated paths silently measure something else and can exit 0 over a real finding"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-phpmd
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

2026-10-05, opencatalogi Woo lane 3: a "scoped phpmd" run passed space-separated file paths. phpmd reads `<source> <format> <ruleset>` positionally, so the second path became the report format and the third the ruleset; it measured something adjacent and exited 0 on a file that had a real finding. Only a whole-`lib` run disagreeing exposed it.

Same lane: phpmd over all of `lib` reported a method at 103 lines that is 67, because a concurrent lane was writing the shared `~/.pdepend` cache. `TMPDIR` does not isolate phpmd; the cache lives under `$HOME`.

**How to apply:** `vendor/bin/phpmd lib/A.php,lib/B.php text phpmd.xml`. Positive-control a scoped run (it must report a known finding) before trusting its 0. For concurrent lanes, isolate the pdepend cache per lane.

Related: [[pdepend-cache-grows-to-tens-of-gigabytes]] [[overriding-home-for-cache-isolation-breaks-the-composer-wrapper]]
