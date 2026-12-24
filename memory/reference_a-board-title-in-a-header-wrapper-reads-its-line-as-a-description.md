---
name: a-board-title-in-a-header-wrapper-reads-its-line-as-a-description
description: "compdiff gapBelowTitle 43-63 on a board side card against 14 live is a board artefact: a title in a flex 1 1 280px header wrapper puts its line within 12 px, so the line reads as a description and the link below counts as content; draw the title as live does (plain child, line-height 1.2) and measure the board alone with the extractor before blaming the app"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-measurement-errors
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-30T08:45:59.147Z
  visibility: public
---

On 30 Nov 2026 (REVIEW-THEMATIQ 23, design-system#1265) the Tq side cards (title, one line, a link) measured `content.gapBelowTitle` 43 to 63 px on the board against 14 px live. Nothing was wrong on live. compdiff's `extract.js` treats a plain, muted, at most two-line element that starts within 12 px under the title as the card's description (part of the header), so the first content becomes the next element: the link, 43 to 63 px down. The board set the title inside `<div flex-wrap><div style="flex: 1 1 280px; gap: 4px"><h2>` with the card's 12 px gap under it, which put the line at exactly 12 px. Live sets the title as a plain child with `line-height: 1.2`, and its line lands at 14 px, so it reads as content.

**Rule:** when a board and live disagree on a gap by more than the card's own spacing, read the extractor's classification first (description vs content, `plainLine` in extract.js), then draw the board with live's element structure. A wrapper that exists only to hold the title changes what the extractor sees, not what the eye sees.

**How to measure a board alone:** load `preview/screens/boards/<Board>.html` over `file://` in Playwright (any installed playwright module, `PLAYWRIGHT_MODULE=~/.local/share/playwright-mcp/node_modules/playwright`), add `parseColour.toString()` plus `extract.js` as a script tag and call `window.__compdiffExtract()`; print `components[].title` and `content.gapBelowTitle`. Fifteen seconds per board, no live stack needed.

Related: [[compdiff-measures-board-vs-live-strict-verdict-tolerances-and-freshness]] · [[compdiff-false-differences-come-from-the-tool-and-from-the-world-moving-under-the-run]] · [[design-system-board-sources-five-traps]]
