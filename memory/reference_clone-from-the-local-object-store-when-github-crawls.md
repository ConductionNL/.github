---
name: clone-from-the-local-object-store-when-github-crawls
description: "2026-09-14: fourteen parallel lanes stalled 20 minutes in git clone at 12 B/s from GitHub; the workspace submodule object stores (apps-extra/.git/modules/<name>) hold the same objects with origin/development refs fetched that day, so a local clone plus a best-effort delta fetch replaces the download"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

At 17:05 on 2026-09-14, with fourteen build lanes each cloning dossiq or openregister from GitHub, `curl` to `codeload.github.com` measured **12 B/s** and every clone sat at 5 to 40 MB after twenty minutes. The link was the bottleneck, not the lanes.

🔑 **The objects are already on the box.** The workspace superrepo keeps each app as a submodule with its store under `~/nextcloud-docker-dev/workspace/server/apps-extra/.git/modules/<local name>` (dossiq is `procest`, integriq `openconnector`, filinq `docudesk`, humaniq `hrmq`, market-intelligence `concurrentie-analyse`), and another session fetches them, so `origin/development` there is usually hours old, not days. A clone from that path is instant and reads only:

```
SRC=~/nextcloud-docker-dev/workspace/server/apps-extra/.git/modules/procest
git clone -q --no-checkout "$SRC" ~/memcap-work/<lane>
cd ~/memcap-work/<lane>
git remote set-url origin https://github.com/ConductionNL/dossiq.git
git checkout -q -B development "$(git -C "$SRC" rev-parse origin/development)"
timeout 180 git fetch origin development && git merge --ff-only origin/development || echo "on the local ref $(git rev-parse --short HEAD)"
```

⚠️ Check the ref's date first (`git -C "$SRC" log -1 --format=%cd origin/development`) and record the starting sha in the PR body when the delta fetch fails; merge `origin/development` before the PR once the link is back. Never write into the workspace checkout or its `.git`: this is the read-only exception to [[two-agents-in-one-checkout-corrupt-each-others-runs]]. The local `hydra` checkout is weeks stale and lacks `diff-check.sh`, so hydra and `.github` still come from GitHub; they are small.

Related: [[the-shared-checkouts-are-stale-and-tools-read-from-them-lie]] (the same stores, the opposite lesson: their WORKING TREES lie, their object stores do not) · [[the-clone-farm-is-the-disk-and-c-is-the-real-limit]].
