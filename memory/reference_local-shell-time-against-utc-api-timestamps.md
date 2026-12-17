---
name: local-shell-time-against-utc-api-timestamps
description: "Comparing the shell's local clock to GitHub API timestamps (always UTC) invented a 2h hang out of a 14-minute job — and a full causal story blaming my own commit."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

`gh api` timestamps are **always UTC** (`...Z`). My WSL shell prompt and bare
`date` are **local** (CEST, UTC+2). Comparing the two silently adds two hours
to the age of everything.

## What it cost

dossiq run 33224263177: E2E `started_at=2026-08-29T00:42:58Z`. My prompt showed
`02:55`. I read that as **2h12m of hang** on a job whose previous run took
21m30s, and went the whole way:

- called the job "hung", not slow;
- diffed the green run against it, found **exactly one** changed file — my own
  spec — and called the cause "unambiguous";
- built a mechanism (single-threaded `php -S` deadlocking on an in-page fetch);
- was ready to cancel the run and ship a fix.

`date -u` said `00:57:23Z`. The job was **14 minutes old** and perfectly healthy.

🔑 **The `timeout-minutes: 45` and `globalTimeout: 38m` that "failed to fire"
were the tell, and I read them backwards.** Two independent timeouts not firing
is overwhelming evidence the elapsed time is wrong — not evidence of a hang
exotic enough to escape both. When a timeout "should have fired and didn't",
suspect the clock before the code.

⚠️ The single-worker `php -S` hypothesis was **also wrong** — the shared
workflow sets `PHP_CLI_SERVER_WORKERS: 8`. Checking it is the only reason I
didn't ship a fix for a second imaginary defect.

## The rule

Timestamp arithmetic against any API: get `now` in the SAME zone, in the same
breath.

    date -u +%Y-%m-%dT%H:%M:%SZ        # never bare `date`, never the prompt

Better, let the API do it — `updated_at` moving proves liveness with no clock
of mine involved.

Same family: a diff that shows one changed file makes a wrong hypothesis feel
*proven*. The corroboration was real; the thing it corroborated was never
measured → [[i-measured-the-wrong-version-three-times]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
