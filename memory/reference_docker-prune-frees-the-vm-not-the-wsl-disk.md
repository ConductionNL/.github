---
name: docker-prune-frees-the-vm-not-the-wsl-disk
description: "On this WSL2 box Docker Desktop stores data in its own VM, so docker prune reclaims GBs while `/` does not move — and the real disk hog was ~/.pdepend, not Docker."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-24T05:26:58.636Z
  hub: dev-environment
  visibility: public
---

2026-08-24, `/` at 99% (4.1G free of 251G) blocking `composer install`
(`errno=28`) and Docker/e2e work.

I spent several rounds pruning Docker: build cache 1.15GB, `docker image prune
-a` 2.39GB, `docker volume prune -af` **6.87GB**. Every one reported real
reclaimed space. **`/` never moved** — it even fell, because other things were
writing concurrently.

🔴🔥 **`docker system df` accounts for the DAEMON's filesystem, which here is
Docker Desktop's own VM — not this WSL distro's `/`.** The tell:
`du -xsh /var/lib/docker` = **16K**, while `docker system df` claimed ~80GB
(17.36GB images + 4GB containers + 59GB volumes). `docker info` still reports
`DockerRootDir: /var/lib/docker` — that path is inside the VM, so the field
looks local and is not. Pruning is not wasted (it frees the VM, which Docker
operations need) but it will never fix a full `/`.

🔑 **The actual hog was `~/.pdepend` (11G) + `~/.pdepend.stale` (15G) = 26GB** —
pdepend/phpmetrics analysis cache, pure and regenerable. Deleting both took `/`
from 4.1G to **29G free** in two commands. `.pdepend` regrew to 1.9G within the
hour just from running `composer phpmd` on two apps, so it is worth re-checking
whenever disk gets tight.

⚠️ **`docker volume prune -f` reclaimed 0B; named volumes need `-a`.** The
default only removes ANONYMOUS volumes, so the first prune looked like "nothing
to reclaim" when 6.87GB was sitting there.

⚠️ **A broad `du /home/rubenlinde` gets killed** (timed out at 280s twice, and
once exited 137). Run it backgrounded to a file, or measure suspect dirs one at
a time with individual timeouts.

⚠️ **Space kept vanishing because two OTHER Claude sessions were running**
(~22h each) writing into `gate19-worktrees` (18G→24G) and `iq-rename` (6G→11G).
Do not delete another session's work dirs to free space — see
[[scratchpad-tmp-is-wiped-on-restart]] for what that costs. Check
`ps -eo pid,etimes,args | grep claude` before blaming a runaway process.
