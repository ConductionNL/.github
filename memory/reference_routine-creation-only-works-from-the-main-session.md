---
name: routine-creation-only-works-from-the-main-session
description: "RemoteTrigger (cloud routine create) is not loadable in sub-agents, and creation is rate-limited to ~10 per rolling minute with HTTP 429; launch cloud lanes from the main session in batches of 9, with short prompts that point at a published brief"
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  visibility: public
---

2026-11-09, openregister SIG round 10c/t1 launch (85 cloud sessions): two sub-agents asked to create routines both reported `ToolSearch select:RemoteTrigger` returned nothing; RemoteTrigger exists only in the main session. Creation limit: about 10 per rolling minute, then HTTP 429 "Try again in Ns" (the refused calls are simply not created; nothing to dedupe).

Each create echoes the whole trigger (~4.5 KB) into context, so 85 creates cost ~400 KB of main-session context. Keep every prompt short: publish the brief on a branch (e.g. `sig-lane-briefs/<round>/<LANE>.txt`) and let the prompt say "fetch it with curl -sf". New routines on this account auto-attach every claude.ai connector (Docs, Drive, Remote).

**How to apply:** the coordinator creates routines itself, 9 parallel creates per message, ~45 s pause between batches, `run_once_at` 2-3 min ahead re-derived from `date -u` per batch. Cloud sessions are not reachable by SendMessage from here (not in ListAgents), so anything a lane must know (deadline, PR rule) goes in the prompt or brief before launch.

2026-11-09 05:33Z addendum: this account runs about **58 cloud sessions at once**. Past that, a fired routine gets a session that logs `Sandbox allocation failed` and is archived without running (worker_status UNSPECIFIED); a slot freed by a finished session is reused by the next fire. Cloud sandboxes here also carry a GH_TOKEN the GitHub API rejects: composer needs `env -u GH_TOKEN -u GITHUB_TOKEN COMPOSER_ALLOW_SUPERUSER=1` plus `composer config -g use-github-api false`.

2026-11-09 07:36Z: the cloud proxy also refuses `gh api --paginate` past page 1 (it follows `repositories/{id}` URLs: HTTP 403), so page by `&page=N`; and a package locked without a git `source` (phpstan) only has an api.github.com zipball (403): build the zip with `git fetch --depth 1` + `git archive` into `~/.cache/composer/files/<name>/<sha1(dist url)>.zip`. Two integrators (I3, I4) died on these before a fix landed in integrate.sh eae552a. 🔑Probe a cloud tool end to end on a real queue before relying on it unattended.

Related: [[a-helper-spawned-by-a-lane-hands-back-to-the-coordinator]]
