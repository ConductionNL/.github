---
name: config-that-keys-on-file-path-breaks-on-a-move
description: "Baselines and test configs key on file path, so a pure file move breaks them in four different ways — none visible in the diff."
metadata:
  node_type: memory
  type: reference
  originSessionId: 347b8ce1-1304-41d8-b815-ced0c4a86f62
  modified: 2026-08-26T10:17:33.431Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **EVERY QUALITY TOOL KEYS ITS SUPPRESSIONS ON FILE PATH, SO A PURE MOVE BREAKS THEM — AND EACH ONE BREAKS DIFFERENTLY.**

Moving `lib/Cron/*` → `lib/BackgroundJob/*` across five apps (2026-08-26) hit **four distinct failure modes**, none of them visible in the diff of a move:

| config | how it fails |
|---|---|
| `phpstan.neon` `excludePaths` | the file stops being excluded → hits a **general** error no baseline can absorb → **aborts the entire run** |
| `phpmd.baseline.xml` | suppression stops matching → **pre-existing violations resurface as new** |
| `phpunit*.xml` testsuite `<directory>` | collects from a directory that no longer exists → **tests stop running and the suite stays GREEN** (a testsuite matching nothing is not an error) |
| a workflow invoking a moved/untracked file | `php composer.phar install` → exit 127 |

⚠️ **A phpstan baseline entry can embed the namespace in its `message` regex, not only in `path`** — openregister's `TransferCheckJob` entry needed both halves changed.

**After any file move, sweep every config for path references that no longer resolve:**

```bash
for f in phpmd.baseline.xml phpstan*.neon psalm*.xml phpcs.xml phpunit*.xml; do
  [ -f "$f" ] || continue
  grep -oE '(lib|src|tests)/[A-Za-z0-9_/.-]+\.(php|js|vue|ts)' "$f" | sort -u | while read p; do
    [ -e "$p" ] || echo "🔴 $f -> $p"
  done
done
```

That sweep also found **three dangling entries unrelated to the move** in openregister — leave those alone and say so, rather than quietly "fixing" someone else's debt inside a refactor PR.

🔑 **A coverage guard that attributes by file path fails EVERY pure move**: hermiq's reported *"adds 72 statements… adding code without tests"* on a diff of **51 additions / 51 deletions where every added line was a `namespace`/`use` line**. Prove it with
`gh pr diff N | grep '^+' | grep -v '^+++' | grep -viE '<expected tokens>'` returning nothing.

Related: [[a-job-class-rename-orphans-its-oc-jobs-row]], [[a-rename-detonates-every-diff-scoped-gate]].
