---
name: an-instance-on-a-mapped-port-cannot-reach-its-own-public-url
description: "A dev Nextcloud published on a host port (localhost:8090 to container :80) cannot call its own absolute URL from inside the container (cURL error 7), so app self-calls built with getAbsoluteURL fail; portaliq now routes them through InstanceLoopback"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  visibility: public
---

2026-10-04, the :8090 throwaway instance (lq-throwaway). portaliq's tasks page said "Uw taken konden niet worden geladen" (`task-service-unreachable`, HTTP 502). portaliq calls OpenRegister on its own instance through the public address, `http://localhost:8090/...`; inside the container Nextcloud listens on :80 and port 8090 exists only on the host, so every call failed with `cURL error 7` (23 times in the log). Action forwarding and availability probes had the same shape.

Workaround that proved it: `Listen 8090` in the container's Apache plus a reload (survives a restart, not a recreate). Real fix, portaliq#1153 `InstanceLoopback`: an admin `internal_base_url` if set, else the absolute URL, and only on a connection-level failure (cURL 5/6/7/35, or 28 with connect_time 0) one retry on `http://127.0.0.1` keeping path, query and the original Host header. A real HTTP answer or a timeout after connecting is never retried. Ruben chose (2026-10-04): a configured internal address keeps the public Host header, and is not itself retried via 127.0.0.1.

**How to apply:** when a server-to-server call to the same instance fails only on a dev box with a mapped port, it is this, not the target app. Other fleet apps doing self-calls need the same treatment.

Related: [[site-parity-programme]] [[a-listening-port-that-resets-every-connection]]
