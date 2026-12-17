---
name: git-commit-with-paths-refuses-untracked-files
description: `git commit -- <paths>` errors on any path git does not already track, and `-m` must come before `--`
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

# `git commit -- <paths>` only accepts TRACKED paths

**Happened 2026-08-29** in openregister, committing 12 new files for flow definition versioning.

`git commit -F msg -- <12 new files>` failed with a wall of:

```
error: pathspec 'lib/Db/FlowVersion.php' did not match any file(s) known to git
```

Pathspec-limited commit resolves paths against the **index and HEAD**. A file git has never seen is not a path it can match — so the safe form from [[git-commit-takes-the-whole-index-not-your-paths]] does not, on its own, work for new files.

## The working form

```sh
git add <the new files>            # stage ONLY yours
git diff --cached --name-only      # confirm the list is exactly yours
git commit -m "..." -- <paths>     # pathspec still limits the commit
```

`git add` + pathspec-limited `git commit` is still safe: the pathspec is what excludes anything another session staged. The `add` is only what makes the new files addressable.

## The second trap in the same command

**`-m` / `-F` must come BEFORE `--`.** Everything after `--` is a pathspec, so `git commit -- <paths> -m "msg"` tries to commit files literally named `-m` and the whole message:

```
error: pathspec '-m' did not match any file(s) known to git
error: pathspec 'feat(flow): pin every run to ...' did not match any file(s)
```

Harmless because it fails loudly — but it fails *after* printing a hundred lines, which reads like the first error cascading.
