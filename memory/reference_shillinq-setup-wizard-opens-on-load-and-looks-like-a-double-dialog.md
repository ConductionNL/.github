---
name: shillinq-setup-wizard-opens-on-load-and-looks-like-a-double-dialog
description: "In shillinq an admin whose setup steps (such as demo data) are unmet gets the setup wizard on page load, so clicking another wizard ('Facturen genereren') shows two dialogs and reads as a wizard that opens twice."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2026-10-17: a lane reported that one click on "Facturen genereren" opened the invoice wizard twice. Six tries on 2.84 and 2.85 showed one click opens one dialog; the second dialog was shillinq's own setup wizard, which opens on page load for an admin while a setup step is unmet.
No fix was needed in shillinq.
**How to apply:** before chasing a "dialog opens twice" bug as an admin, check whether one of the dialogs is the setup wizard; test as a non-admin or with setup complete. Related: the screens pixel tool stubs `/api/setup/status` to keep this wizard away (see a-measuring-stub-can-be-the-bug-you-chase).
