---
name: example-set-links-written-straight-into-or-skip-the-apps-side-effects
description: "Example-set objects are written directly into OpenRegister, so app logic that only runs through the app's own API (dossiq moving a linked document's file into the case folder) never runs; the data exists but the screen is empty."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Case e0b306d2's four documents were on :8080 (records, links, PDFs attached) but the Bestanden tab was empty: the tab lists the case's own folder plus rows for documents whose `fileId` is set, and the set's document records had an empty `fileId` and the files stayed in each document's own folder. dossiq only homed files (`DocumentJoinHoming::home()`) in the ZRC API and a repair step that skips records without `fileId`. Fix: dossiq #4690 listener `DocumentJoinHomingListener` on link create/save, plus openregister #4956 (install check counts a file as present by file id). Joins stored before the listener need the repair step's version bumped (step version 2, runs on next occ upgrade).
Same family: an orphan task survived a plan-item revert (`ExampleSetCasePlans::revert()` deleted the item, not the task it realised; openregister #4958); a measuring query read 0 files because it filtered the link on `zaak` while the field is `case`; DwellTimeAnalyzer read `createdAt` (not in the schema, so OR drops it) or `@self.created` (install time), so seeded status records last zero hours.
**How to apply:** after seeding, probe the screen's own endpoint as the viewing user; when a seeded relation "is there" but the UI is empty, look for side effects the app only performs through its API, and check the filter field name.
