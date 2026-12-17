---
name: the-box-serves-a-branch-that-predates-your-merge
description: "A preflight/validate refusal on the shared :8080 box can mean the CONTAINER is behind, not that the document is wrong — openregister was bind-mounted at another session's branch that did not include development."
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-20T03:05:35.742Z
  hub: hub_platform
  visibility: public
---

2026-08-20, task-2.2 benchmark. `POST /api/flow/validate` refused a
**generated** flow:

```
openregister.object-write (step write) — config key(s) skipWhen,
which that node never reads
```

The generator was right and the flow was right. **The box was behind.**
`skipWhen` is on openregister `development` (`a1006a8`, 8 occurrences in
`ObjectWriteNode`), but `custom_apps/openregister` was bind-mounted at branch
`chore/dedupe-ratelimit-prose` (`3bc76ca`) — **another session's branch**, which
did not include `development` at all:

```bash
git merge-base --is-ancestor origin/development HEAD   # -> false
```

🔑 **When a shared-symbol capability "does not exist", check what the CONTAINER
has, not what `development` has:**

```bash
docker exec nextcloud grep -c skipWhen \
  /var/www/html/custom_apps/openregister/lib/Service/Flow/Nodes/ObjectWriteNode.php
```

The same run also stalled at `status: running` with `marking: []`, `log: []`, no
error, through 65 s of foreground `cron.php`, with `FlowRunWorker` registered —
consistent with an engine too old to run the generated document, though that
alone does not prove it.

⚠️ **Do NOT switch the shared checkout to fix this** — it belongs to whoever put
it there, and a branch switch on the bind mount 503s the whole instance
([[branch-switch-on-bind-mount-triggers-503]]). Report the blocker with
the two shas instead.

Related: [[a-stub-never-fires-when-the-real-class-is-cloned]] (the CI
form of the same thing — app CI clones openregister at `ref: development`), and
[[shared-checkout-branch-switched-under-me]].
