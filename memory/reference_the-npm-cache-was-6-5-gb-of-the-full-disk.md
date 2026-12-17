---
name: the-npm-cache-was-6-5-gb-of-the-full-disk
description: On this box `~/.npm` grew to 6.5 GB, more than every working clone combined; `npm cache clean --force` is the first disk recovery move, not deleting checkouts
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

2026-09-08, `/home` sat at 100% with 332 MB free and builds were failing with "Unable to write index" and silent webpack stalls. I deleted finished competitor clones, three sparse repos and a worktree to claw back ~1.5 GB. Then `du -sh ~/.npm` showed **6.5 GB**, larger than all three dossiq clones with their `node_modules` put together. `npm cache clean --force` returned it in seconds.

**Why:** every `npm ci` in every lane writes its tarballs to the one shared cache, and nothing prunes it. Playwright browsers (`~/.cache/ms-playwright`, 1.3 GB) and the composer cache (201 MB) are the next two.

**How to apply:** when the disk is full, measure `~/.npm`, `~/.cache/ms-playwright` and `~/.cache/composer` BEFORE deleting any checkout; deleting work you still need to reach a number the cache would have given you for free is the expensive mistake. Related: [[docker-desktop-images-do-not-live-on-home]].
