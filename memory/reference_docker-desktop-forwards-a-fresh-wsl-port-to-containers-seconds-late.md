---
name: docker-desktop-forwards-a-fresh-wsl-port-to-containers-seconds-late
description: "A container reaching a stub just started in WSL (host.docker.internal:4180, the DigiD stub) is refused for 5-12 s after the stub starts and later drops for ~30 s at a time, so OIDC sign-in answers oidc_failed; retry the sign-in"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  originSessionId: a754bd16-2dbe-4179-9f48-df8be1d4901c
  modified: 2026-10-15T21:19:07.383Z
  visibility: public
---

Measured 2026-10-02 with curl from the `lqtmp-nc` container while running learniq's parent e2e (po-parent-flows) on :8090. The DigiD/OIDC stub listens on WSL port 4180. Right after the stub starts, the container's connection to it is refused; it gets 200 about 5 to 12 s later. During long runs the forward also went unreachable for about 30 s at a time, and in those gaps `oidc/start` itself answered 400 `oidc_failed`.

It reads as a portaliq sign-in bug and is not one. The spec now retries sign-in up to 8 times with a 300 s `beforeAll`. On 2026-10-03 a later run found the container could not reach the stub at all (`curl host.docker.internal:4180` returned 000), and on 2026-10-04 another session's stub was holding port 4180.

Related nuisance on the same instance: for a few seconds after a container restart the dev-login route answers `{"error":"not_found"}`; wait and retry.

**How to apply:** before blaming sign-in, curl the stub from INSIDE the container; check nobody else holds 4180; build retries into any e2e that starts a host-side stub.

Related: [[a-listening-port-that-resets-every-connection]]
