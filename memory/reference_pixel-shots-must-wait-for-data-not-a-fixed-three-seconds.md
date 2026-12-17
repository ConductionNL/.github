---
name: pixel-shots-must-wait-for-data-not-a-fixed-three-seconds
description: "Under build load the :8080 reads take 3 to 10 seconds, so a board measurement shot 3 seconds after load captures spinners and scores a working page as broken; settle 12 seconds or until real data is on the page."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

16 Oct 2026, screens round 12: the pipelinq admin-and-flows builder chased "admin-page spinners" as a defect. Every read did answer, but with ~25 lanes building it took 3 to 10 s, while the live lanes took their screenshot 3 s after load. Both live lanes moved to `--settle 12000` (or until real data shows) and re-measured the admin boards.
**How to apply:** a measuring harness waits for a data-bearing selector (or a settle long enough for the loaded box), and a verdict that reports spinners or empty cards is first re-shot with a longer settle before anyone treats it as a page defect.

Related: [[an-empty-page-beats-the-board-structure-on-pixel-diff]] [[screens-board-look-round6]]
