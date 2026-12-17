---
name: composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass
description: "`composer phpmd` runs all of lib/ in one process and is OOM-killed on this box, so the run that \"passed\" had died; a per-directory sweep found two real violations it hid"
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T19:28:06.349Z
  hub: hub_ci-local-verdicts
  visibility: public
---

**`composer phpmd` analyses the whole of `lib/` in one process and gets
OOM-killed here.** The wrapper reports that as a pass, so a green `phpmd` line
can mean "died before finishing".

Measured on dossiq 2026-09-04: `composer phpmd` exited 0 while
`DemoDataService::install()` was over BOTH thresholds:

```
CyclomaticComplexity   install() has a Cyclomatic Complexity of 10. Threshold is 10.
ExcessiveMethodLength  install() has 101 lines of code. Threshold is 100.
```

🔑 **Sweep per directory, cap the memory, and report the failures yourself:**

```
for d in lib/*/; do
  php -d memory_limit=2G ./vendor/bin/phpmd "$d" text phpmd.xml >/dev/null 2>&1 \
    || echo "PHPMD FAIL: $d"
done
```

⚠️ **And do not print a summary line the loop cannot justify.** A first version
of that sweep ended with `echo "phpmd: clean"` unconditionally, which printed
"clean" on the same run that printed `PHPMD FAIL: lib/Service`. The echo has to
be conditional on the loop, or absent.

**Why the violation existed is its own lesson.** Two separate, individually
fine changes landed on one method: #1806 added a payload narrowing and #1808
added a counter and a guard. Each was one line and one branch under the limit
alone; together they were one over. **A threshold reached by merging is nobody's
diff and belongs to whoever notices.**

Related: [[a-full-tree-phpmd-run-oom-kills-the-host-and-the-session]],
[[read-the-exit-code-not-the-summary-line]], [[hub_ci-lies]].
