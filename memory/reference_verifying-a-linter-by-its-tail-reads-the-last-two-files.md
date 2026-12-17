---
name: verifying-a-linter-by-its-tail-reads-the-last-two-files
description: I confirmed "phpcs clean" from `| tail -20` of a full-tree run; the tail is the last two files, not the verdict, and one real error sat 600 lines up.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

`phpcs --standard=phpcs.xml lib/ | tail -20` shows the **last two files scanned**.
It is not a summary and there is no verdict line at the end. I read one, saw two
files with `FOUND 0 ERRORS AND 1 WARNING`, and reported phpcs clean. CI then failed
on `MilestoneService.php`, whose `FOUND 1 ERROR` block sat ~600 lines earlier.

`--report=summary` is no better on its own: it prints a grand total across every
file, so `9444 ERRORS` (almost all pre-existing, in `tests/`, which CI does not
scan) tells you nothing about whether YOUR change is clean.

🔑 **Verify by exit code, scoped to what CI actually scans:**

```bash
./vendor/bin/phpcs --standard=phpcs.xml --runtime-set ignore_warnings_on_exit 1 lib/ >/dev/null 2>&1; echo $?
```

`0` is the only pass. The hydra gate runs exactly that flag, because phpcs warnings
never reach the exit code but the gate wanted that stated explicitly. Under phpcs 3
exit `1` = errors present, `2` = errors present and at least one is phpcbf-fixable;
neither ever means "warnings only". Counting also works: `--report=full | grep -c '| ERROR'`.

Same family as [[head-on-a-pipeline-sigpipes-the-command-and-reports-zero]] and
[[would-the-instrument-say-the-same-thing-if-it-were-broken]] — ask what the command
would print if the thing WERE broken. `tail -20` prints the same twenty lines either way.
