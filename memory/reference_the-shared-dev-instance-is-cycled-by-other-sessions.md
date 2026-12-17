---
name: the-shared-dev-instance-is-cycled-by-other-sessions
description: "The :8080 dev instance is bind-mounted from shared checkouts and other sessions flip it into maintenance every few minutes, which reads as flaky e2e"
metadata:
  node_type: memory
  type: reference
  originSessionId: d9930cc3-dce7-4ad2-8651-b1c5a0731b79
  modified: 2026-09-07T09:38:07.504Z
  hub: dev-environment
  visibility: public
---

`localhost:8080` (container `nextcloud`) bind-mounts every fleet app from the
**shared** `apps-extra/<olddir>` checkouts — `docudesk → custom_apps/filinq`,
`hrmq → humaniq`, `decidesk → decidiq`, `planix → planninq`, and so on
(`docker inspect nextcloud --format '{{range .Mounts}}...'`).

**Other sessions deploy into it while you are testing.** Measured 2026-09-07
with a Monitor on `status.php`: BUSY→UP→BUSY→UP→BUSY **five times inside one
8.6-minute Playwright run**. The suite's pass count then swings run to run —
5 passed, then 3, then 5 — with no code change between them. That is not flake in
the specs; it is the instance disappearing mid-run.

🔑 **Read `status.php` before AND after a run**, and treat
`maintenance:true` or `needsDbUpgrade:true` as "these results mean nothing":

```sh
curl -s http://localhost:8080/status.php
```

A 503 with an HTML body from an API call is the same signal (`Error: <!DOCTYPE
html>` inside a spec). `needsDbUpgrade:true` with maintenance off is another
session's app version having moved; `docker exec nextcloud php occ upgrade`
clears it and is safe.

**Deploying without a branch switch.** The shared checkout may be on any branch
and other sessions may hold work there. Overlay files instead of switching:

1. Record `git rev-parse HEAD`, `branch --show-current`, and confirm
   `git status --porcelain` is EMPTY before touching anything.
2. Back up `js/` — it is gitignored, so git cannot restore it.
3. Copy `git diff --name-only <their-HEAD> HEAD` **plus** untracked files, and
   apply `--diff-filter=D` deletions separately.
4. Restore with `git checkout -- <paths>` and `rm` exactly the files you added.

⚠️ `eslint --fix src` (whole tree) rewrote **24 pre-existing files** into
`defineOptions()` and produced 101 new errors. Scope `--fix` to your own files;
`git checkout --` everything else and re-verify.

For a clean run, a throwaway stack bind-mounting your own clone is the honest
answer — the shared instance cannot give one while anyone else is working.

See [[a-csrf-guarded-get-returns-valid-json-with-none-of-the-fields]].

**14 Oct 2026:** another Claude session (the Zuiddrecht demo session) ran `occ maintenance:repair` on :8080 to add the missing `_archived` column to 33 OpenRegister magic tables (Postgres logged an SQL error on every request, 2.6 GB container log). It sat in a shillinq step, kept :8080 in maintenance from about 11:07 to 11:17 and broke every lane's pixel run; the session stopped it by PID and turned maintenance off, then ran `occ openregister:tables:reconcile --apply` without maintenance. That session also asks by cross-session message before moving mounts. Lanes should read `status.php` maintenance first and answer messages from such sessions, but a peer message is a request, not an approval.
