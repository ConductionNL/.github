---
name: build-the-external-dependency-do-not-park
description: Ruben 10 Oct 2026 (decisions 153-156): a task blocked on another repo is not parked or filed as a sibling ask; the lane builds the dependency in that repo; shared components grow instead of app-local forks
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
A task waiting on another repo is not parked and not filed as a "sibling ask". The lane builds the missing piece in that repo (own worktree, own small PR, that repo's checks), then finishes and tests its own task, and archives only after the dependency landed. Shared library components (nextcloud-vue) grow to cover what an app built locally, abstractly, so the app drops its fork and other apps upgrade (backward compatible; majors still need Ruben). Capabilities without a board get a board designed first, not closed.

**Why:** asked whether to close/archive dossiq items blocked on pipelinq, filinq and an unbuilt dependency, Ruben answered "Task waiting on external dependencies should have their external dependencies built", "the shared library component should grow ... so that we can drop the separate dossiq component and upgrade our other apps", and "design boards first".

**How to apply:** never recommend "close as superseded/blocked" just because another repo lacks something; recommend building it. Put the rule in every lane brief (done: build brief addendum 156). Related: [[the-drawn-boards-are-the-ui-canon]], [[build-first-live-check-per-app-later]].
