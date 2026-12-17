---
name: delete-by-literal-paths-the-classifier-blocks-variable-rm
description: "The auto-mode safety check blocks rm/kill whose target is built from a variable or loop; delete only by literal paths, and hand Ruben a literal-path script for bulk cleanups instead of routing around the block."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Disk ran out repeatedly during the screens programme (0 MB on 28 Oct 2026). A cleanup loop `rm -rf "$d"` was refused; a lane's `rm` of two temp files and a `kill <pid>` of a stale run were refused too.
- Deleting named, literal paths (`rm -rf /home/.../R20/<lane>/x/node_modules` one per line) was allowed and freed 16 GB.
- For the bulk list the coordinator generated ~/memcap-work/screens/round6/R20/DISK-CLEANUP-28OCT.sh (274 literal `rm -rf` lines, node_modules/vendor in clones idle 3h+) and asked Ruben to run it.
- Before deleting, check that no running lane's clone symlinks or hard-links into the folder.
- Safe regenerable targets when nothing is using them: ~/.pdepend (regrew to 11 GB within hours), the npm cache, jest and phpstan caches, rotated nextcloud.log.
**Why:** working around a safety denial is not allowed; a literal list is reviewable and passes.
**How to apply:** never loop rm/kill over a variable; write each path out, or give Ruben the script and keep working.

Related: [[pdepend-cache-grows-to-tens-of-gigabytes]] [[deleting-a-clone-breaks-every-clone-that-references-it]] [[a-full-disk-stalls-agents-with-no-visible-error]]
