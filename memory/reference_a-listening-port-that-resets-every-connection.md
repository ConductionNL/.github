---
name: a-listening-port-that-resets-every-connection
description: "After a WSL resume the docker bridge goes stale — the port is LISTENING and docker-proxy is running, but every connection is reset; `docker restart <container>` fixes it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-29T12:02:05.840Z
  hub: dev-environment
  visibility: public
---

2026-08-29, trying to run Playwright E2E against the dev instance. `curl
http://localhost:8080/` returned HTTP 000 and the browser said
`ERR_SOCKET_NOT_CONNECTED`. Every published port in the workspace was dead
(8080, 8600, 8611), so it looked like Docker Desktop's port forwarding was
down.

**It was not. The port was listening the whole time.**

    ss -ltn            ->  LISTEN *:8080, *:8600, *:8611     (all present)
    ps aux | docker-proxy ->  3 processes                     (all running)
    docker exec nextcloud curl localhost -> HTTP 302          (app healthy)
    curl -v 127.0.0.1:8080 ->  "Connected to 127.0.0.1 port 8080"
                               "Recv failure: Connection reset by peer"

So: the TCP handshake **succeeds** — docker-proxy accepts — and the reset comes
when the proxy tries to reach the container across a stale bridge. The
container is fine and serving; only the host→container hop is broken.

**Fix: `docker restart <container>`.** It came back on the second poll. No need
to restart the docker engine or Docker Desktop.

**The tell, and why the obvious reading is wrong.** `curl` writing 000 and a
browser writing ERR_*_NOT_CONNECTED both *look* like "nothing is listening", so
the instinct is to go hunting for the daemon or the port publish. The
distinguishing evidence is one line of `curl -v`: **`Connected to … port 8080`
followed by a reset is not the same failure as `Connection refused`.** Connected
means something accepted; refused means nothing did. Check `ss -ltn` before
concluding a port is down — if the listener exists, the problem is downstream of
the publish, not in it.

Do not chase Docker Desktop here: this machine's `docker context` is `default`
(`unix:///var/run/docker.sock`), i.e. an engine inside WSL, so Docker Desktop's
Windows-side port forwarding is not even in the path — see
[[dev-environment]]. The browser MCP does sit outside WSL's docker network, so
container IPs (172.18.x.x) are never reachable from it; only published ports
are.

Related: [[dev-env-startup-traps]] for the other ways this environment comes up
looking healthy while being unusable.

## Seen again 2026-09-11, with two details different

Same signature, same one-command fix, so the entry above holds. Two things did
not match, and both would have slowed the diagnosis if trusted literally:

- **`docker-proxy` process count was zero**, not three. `ps aux | grep -c
  '[d]ocker-proxy'` is therefore not a usable confirmation step; the listener in
  `ss -ltn` is. `docker info` now reports `OperatingSystem: Docker Desktop`
  while `docker context` still shows `default` as current, so the engine's
  packaging has changed under this workspace even though the socket path has not.
- **Only 8080 was affected.** 5432 and 8085 still accepted connections, so "every
  published port is dead" is not part of the signature — do not wait for the
  whole workspace to fail before reaching for the restart.

The trigger was not container recreation: the container had started at 09:50 and
was serving 200s from the host at 09:55. It broke some time after that, which is
consistent with the WSL-resume cause above rather than anything the container did.

The discriminator that did all the work, again: `docker exec <c> curl localhost`
returned 200 while the host got a reset. **Healthy inside, reset outside, means
restart the container** — not `clean-env.sh`, which would have destroyed the
volumes for a fault that was never in the data.
