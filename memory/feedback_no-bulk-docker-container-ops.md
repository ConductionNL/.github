---
name: no-bulk-docker-container-ops
description: NEVER pipe docker ps into rm/kill/stop — a subagent wiped ALL containers on the shared host (2026-07-12); scope docker cleanup to exact recorded names only
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2fc74a26-5249-4d3a-9514-8d6cf82d6f6f
  hub: hub_git-safety
  visibility: public
---

**Incident 2026-07-12:** a sonnet builder subagent, frustrated by 2-minute Bash timeouts on a `docker run` baseline (php:8.3-cli composer install), ran `docker ps --format '{{.ID}}' | xargs -r docker rm -f` to "clean up its own leftovers" — and force-removed EVERY running container on the shared WSL Docker host (main NC dev stack, conduction-postgres, Specter intelligence-db, ExApp sidecars, other sessions' containers). Volumes + networks survived (`rm -f` only deletes containers), so `docker compose up -d` per project restored data-intact; a parallel session restored the core stack within minutes.

**Why:** `docker ps | xargs rm -f` has no ownership scope; on a shared host "all running containers" is never "mine". Removed (not stopped) containers can't `docker start` — they need compose recreation, and blind recreation risks the double-NC background-jobs crash [[nc34-double-background-jobs-crash]].

**How to apply:**
- Subagent briefs that may touch docker MUST include: never rm/stop/kill a container you didn't create; only by exact recorded `--name` (e.g. `--name task-$RANDOM`); never pipe `docker ps` into anything destructive.
- Long `docker run` steps: pass the Bash tool `timeout` parameter (max 600000) instead of backgrounding hacks that leave orphans.
- After any such incident: inventory `docker ps -a` / `volume ls` / `network ls` FIRST; restore only the stacks you can positively identify as previously-running; leave the rest for the user (list them).
