---
name: php83-impossible-on-focal-ppa-purged
description: "RESOLVED 2026-08-20 — WSL box upgraded focal→jammy→noble (Ubuntu 24.04); native PHP 8.3.6 installed, docker-run php shims deleted"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1003c2da-826f-4f96-bdf3-6aeea26c8027
  modified: 2026-08-19T23:13:54.799Z
  hub: dev-environment
  visibility: public
---

**RESOLVED 2026-08-20.** The WSL box was upgraded in place focal → jammy → noble (**Ubuntu 24.04.4**) via two `do-release-upgrade` hops (needed `Prompt=lts` in /etc/update-manager/release-upgrades; WSL "reboot" between hops = `wsl --shutdown` from Windows).

**Current state (final, verified 2026-08-20):**
- `php` = **native /usr/bin/php8.3 (8.3.6)**, pinned via `update-alternatives --set` (**manual mode** — this is what prevents reverting; auto mode would flip to 8.4 as "best version"). Fleet CI primary is 8.3 (matrix ["8.3","8.4"]), so `php`=8.3 IS parity.
- **Native php8.4 (8.4.24) installed alongside** from **ppa:ondrej/php noble** (`ondrej-ubuntu-php-noble.sources`) — invoke as `php8.4` for matrix-leg checks. The PPA will also upgrade 8.3.6 → ondrej 8.3.x on future apt upgrades (fine).
- CLI `memory_limit = -1` (unlimited) on both.
- **ALL docker-run php shims in `~/.local/bin` are DELETED** (php, php8.3, php8.4). No PHP goes through docker anymore.
- `~/.local/bin/composer` execs `/usr/bin/php8.3` + `~/.local/share/composer.phar` (Composer 2.10.2).

**Gotchas hit during the upgrade (reusable):**
- Orphaned newer PPA packages (8.3.10 focal-era extensions) deadlocked noble's 8.3.6 install — `apt purge 'php8.3-*'` first, then install.
- Running `do-release-upgrade` for hop 2 **without `wsl --shutdown` after hop 1** downloaded the wrong (jammy) tool onto an already-jammy system → "no entry about impish" warning; answer N, restart WSL, retry.
- Historical (pre-upgrade) facts: ondrej PPA served an EMPTY index for focal; `php -v` hangs under load meant the docker shim waiting on the daemon (load avg 30–50 from chrome-headless fleets).
