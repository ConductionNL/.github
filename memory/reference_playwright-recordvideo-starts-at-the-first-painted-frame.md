---
name: playwright-recordvideo-starts-at-the-first-painted-frame
description: "Playwright recordVideo starts at the page's first painted frame (its first navigation), not at newPage, so times measured from page creation run seconds ahead of the video."
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-e2e-playwright
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-23T20:29:51.101Z
  visibility: public
---

A Playwright `recordVideo` file begins with the page's first painted frame, which in practice is the first navigation, not the moment `context.newPage()` returned. Anything that happens between page creation and the first `goto` (for example awaiting another page's `video.delete()`) is not in the video. Timestamps measured from `newPage` therefore run ahead of the video's own clock: 3.9 s in the demo-film recorder on 23 Nov 2026.

**Effect seen:** the film's trims (cut each loading wait to 0.35 s) and the audit's frames landed 3.9 s late. The loading stayed visible, a static stretch was cut instead, and an audit frame showed a menu that opened seconds later.

**How to apply:** anchor video time on the scene's first navigation (`~/sig-lanes/demo-movie/record/record.js` sets `videoStart` at the first `go()`), or shift every logged time by the first step's start (`trims.py`, `audit.js`). Verify with a frame grid that has the video's own timestamps burnt in (ffmpeg `drawtext` with `%{pts\:hms}`) before trusting any cut list.

Related: [[a-frame-audit-judges-every-frame-of-that-take-fresh]], [[pixel-shots-must-wait-for-data-not-a-fixed-three-seconds]]
