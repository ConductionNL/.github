---
name: remote-agent-isolation-runs-on-the-laptop
description: "An Agent launched with isolation 'remote' from this workspace ran on Ruben's own WSL laptop (worktree-isolated), not in the cloud; and Ruben keeps Docker builds local because the CI/CD is over capacity"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Probed 30 Nov 2026 when Ruben asked to "move everything you can to the cloud": an Agent with `isolation: "remote"` reported Docker Desktop 4.57.0 / engine 29.1.3, 14 CPUs, 23 GB RAM, the Linux 6.6.87.2-microsoft-standard-WSL2 kernel and the laptop's own disk. So it was this machine in a worktree, not a cloud sandbox. It offloads nothing: no space, no CPU, no RAM.

The only real off-laptop option was GitHub Actions as a build farm. Ruben declined it: "let's keep them local, our CI/CD is over-reached as it is."

**How to apply:** don't propose "remote" agents to save local resources. Heavy demo-stack builds (ConductionNL/zuiddrecht, ConductionNL/frankendesk snapshots and images) stay on the laptop. Free space by removing finished clones and images that no container uses (check `docker ps -a --filter ancestor=<img>` first: other sessions' stopped containers hold old versions). Related: [[zuiddrecht-demo-repo]], [[dev-env-startup-traps]].
