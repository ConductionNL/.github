---
name: docker-test-environments-get-pruned-keep-them-scripted
description: "Between 19 and 30 Nov 2026 something on the host removed the Ceph test containers, their VOLUMES and their images (stopped MinIO containers survived); a hand-built Docker test environment is not durable, keep every one as a rebuild script"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  originSessionId: 882790cb-b758-4017-908c-29b8143af36b
  modified: 2026-11-30T08:20:35.395Z
  visibility: public
---

On 30 Nov 2026 the VNG Ceph environment (`cmp-ceph-rgw`, `cmp-ceph-nextcloud`, volumes `cmp-ceph-etc`, `cmp-ceph-var`, `cmp-ceph-nextcloud-html`, and the `quay.io/ceph/demo` and `amazon/aws-cli` images) was gone. The demo Nextcloud `vng-demo-nextcloud` survived but lost the bucket behind its primary storage. Stopped MinIO containers and their volumes were untouched, so it was a cleanup that removed some objects, not a full wipe; the culprit is unknown (another session's disk cleanup or a `docker system prune --volumes` are the likely suspects). Already on 18 Nov images disappeared mid-run.

**How to apply:** treat any Docker test environment as disposable. Write it as an idempotent script (`up`/`seed`/`down`/`destroy`, pinned digests) in a durable directory, never `/tmp` (which a WSL restart also wipes, see [[scratchpad-tmp-is-wiped-on-restart]]). Keep evidence and recordings in the repo, not in the environment. The VNG one lives at `~/vng-archief/env/ceph-env.sh` (a private note).
