---
name: freeze-8080-on-a-review-build-while-ruben-reviews
description: "When Ruben validates screens on :8080 himself, put :8080 on one named review build that holds all current work (including unreleased library fixes via a local package), keep it fixed while he reviews, tell him before it changes, and give him a per-board review page with design link, live link, measured deviations and OK/not-OK marks."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Ruben, 19 Oct 2026: "can we get that env in such order that i can use it to validate the work screen for screen? Like the margins that are still off?" Before that he asked which localhost and URL to review on, and then reported lines under widget headers that the fix had already removed, because :8080 still ran the old library.
**Why:** the measuring lane rebuilt :8080 for every round, so the screen changed under him, and fixes in unreleased library batches were invisible on :8080.
**How to apply:**
- Build review versions (r17, r18, ...) that contain the latest app work plus the unreleased nextcloud-vue batch from a local package; the measuring agents measure exactly that build; builders don't touch :8080.
- Tell Ruben the URL (http://localhost:8080/apps/dossiq/, login pieter), to hard-reload with Ctrl+Shift+R, what is in and not in the build, and warn him before :8080 changes.
- Give him one review page per round: per board the design link, the live link with the clicks to reach dialogs and tabs, the measured differences per element, a "not measured" count, and OK / not-OK plus a note stored where the builders can read it (a claude.ai artifact with the `db` store worked).

Related: [[8080-is-an-example-environment]] [[screens-judge-components-look-and-feel-not-data]] [[dev-instance-unversioned-js-stale-bundle]]
