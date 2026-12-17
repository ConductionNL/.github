---
name: jest-with-two-workers-oom-killed-the-docker-environment
description: "Chaining jest+stylelint+eslint, and later jest --maxWorkers=2 alone, OOM-killed the host and took the nextcloud + conduction-postgres containers down twice"
metadata:
  node_type: memory
  type: reference
  originSessionId: 37aa3d96-2cb3-4d95-a929-9ec0a132d892
  modified: 2026-09-03T14:05:25.290Z
  hub: dev-environment
  visibility: public
---

On this box, nc-vue's jest suite (625 suites / 7400+ tests) is enough to OOM the
host when other sessions are loaded. It happened **twice** on 2026-09-03:

1. `npx jest && npx stylelint && npx eslint` chained in one shell → exit **137**
2. `npx jest --maxWorkers=2` alone → exit **137**

Exit 137 is SIGKILL. Both times it killed the **`nextcloud` and
`conduction-postgres` containers**, which every other session on the box shares.
Everything else restarted (Docker Desktop came back), those two did not.

🔑 **Use `npx jest --runInBand`.** It takes ~290s instead of ~135s and does not
kill anything. Never chain the three linters and the suite in one command.

🔑 **Recovery**: the project is `openregister`, the compose file is
`workspace/server/apps-extra/.github/docker-compose.yml`:

```bash
docker compose -p openregister -f workspace/server/apps-extra/.github/docker-compose.yml up -d nextcloud
```

⚠️ `docker compose up -d nextcloud` from `nextcloud-docker-dev/` starts the
**`master-*`** stack instead, including a proxy binding :80/:443. Read
`docker inspect <name> --format '{{index .Config.Labels "com.docker.compose.project"}}'`
first. Same family as
[[a-full-tree-phpmd-run-oom-kills-the-host-and-the-session]].

⚠️ After a DB restart the instance can sit in **maintenance mode** with
`needsDbUpgrade: false`, answering 503 on every URL. Before clearing it, check
`docker exec nextcloud sh -c "ps aux | grep '[o]cc '"` — on 09-03 an
`occ maintenance:repair` from another session was genuinely running, and
clearing maintenance would have broken it.

Addendum (harvest 2026-10-26, session a2e60d1a, nextcloud-vue #1355, 2026-10-07): for the nextcloud-vue full jest suite (906 suites, 11k tests) run inside `systemd-run --user --scope -p MemoryMax=4G`, the default worker count was OOM-killed (exit 143, `oom-kill` in the journal, no test failed). `npx jest --maxWorkers=2 --workerIdleMemoryLimit=700MB` inside the same 4G scope completed green; the memory cap is what kept the host alive, and `workerIdleMemoryLimit` is what kept two workers within it. App production builds in that programme ran inside `systemd-run --user --scope -p MemoryMax=7G` (a dossiq build was killed at 4G during minification).
