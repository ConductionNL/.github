---
name: hermiq-sidecar-egress-jail-optional-and-inactive
description: "The hermiq-llm-runner egress jail could NEVER start (image sets USER node, so iptables is denied even with NET_ADMIN) and is the wrong control for CDN hosts anyway (pins IPs at boot; github.com rotation gave 2-in-3 clone failures at 135s each) — every test assertion about it was a grep over its source"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-01T08:27:12.887Z
  hub: hub_platform
  visibility: public
---

2026-08-01. I claimed the hermiq ExApp "fences itself" and closed
`hydra-flows-first-port` 4.3 on it. Wrong twice over. Fixed in hermiq#96.

**1. The deployed sidecar had NO fence.** Base-image entrypoint, `CapDrop []`,
writable rootfs, shared network, no iptables, `example.com` reachable while not
on `RUNNER_ALLOWED_HOSTS`.

**2. 🔑🔥 The jail could NEVER have started.** The Dockerfile sets `USER node`,
so `deploy/egress-entrypoint.sh` never ran as root — despite its own header
saying "Starts as ROOT" and its last line dropping privileges via `gosu`.
**`--cap-add=NET_ADMIN` does not help: a capability is not in an unprivileged
user's permitted set.** It died on
`iptables: Could not fetch rule set generation id: Permission denied` and the
container EXITED. Needs `--user 0:0` beside NET_ADMIN; nothing said so.

**3. 🔥🔥 And an IP-pinning jail is the WRONG CONTROL for a CDN-fronted host.**
It resolves each allowed host once, at boot, and pins those IPs. github.com
rotates (140.82.121.3/.4/.9), so three identical `git clone` runs gave:

    run 1: FAILED  connect to github.com:443 after 134815 ms
    run 2: FAILED  connect to github.com:443 after 135073 ms
    run 3: OK      (36s)

2-in-3 failure, **135 s each**, each looking like a flaky network rather than a
policy decision. Worse than no fence — it teaches operators to distrust the
error. Use the governed CONNECT proxy: it resolves per connection and asks the
PDP by **hostname**, so rotation cannot defeat it and a denial is immediate.

🔑🔥 **The reason this survived: EVERY test assertion about the jail was a `grep`
over its source** ("sets default-DROP on OUTPUT", "no wildcard ACCEPT"). A green
suite said nothing about whether the container was hardened, or whether the
script could even execute. Same family as
[[dependency-bump-no-build-exercises]] and
[[api-green-is-not-ui-green]].

**How to apply:** never claim a container-level control from the repo. Prove it
against the RUNNING container — `docker inspect` for Entrypoint / CapDrop /
ReadonlyRootfs / NetworkMode — plus a **positive control** (reach a forbidden
host, confirm it FAILS) *and* repeat runs, because an IP-pinned allowlist passes
intermittently. Also: an opaque `exit 128` hid this for an hour — always surface
the child's own last lines.

Related: [[hermiq-llm-runner-exapp-deploy]],
[[or-broker-hostlocked-proxy-cannot-be-injected]].
