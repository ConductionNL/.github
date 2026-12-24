---
name: design-canvas-artboards-need-a-local-render-check
description: Design (canvas) artifacts cannot be screenshotted from here; a local flattener found a helmet CSS leak and 20 clipped frames on the first school canvas
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

Building Design-type canvases (`.dc.html` artboards) for the school themes on 2026-10-05, the canvas type says "never verify". Following that blind shipped two real defects on the first canvas (De Wilgenboom):

- A `<helmet>` rule in an imported artboard (`Voet`: `a{color:#fff}`) leaks into every importing page: links went white on white.
- 20 of 30 pages were taller than their frames (home 2738 px in a 2180 px frame), so the canvas clipped them.

The published canvas cannot be screenshotted headless (Cloudflare bot check on claude.ai) and the browser MCP may be down. What works: `~/memcap-work/school-design/{lint.py,preview.py,fit.py}`: static lint, a flattener that runs `renderVals()` in node and expands `sc-for`/`sc-if`/holes/`dc-import` to plain HTML for headless Chrome, and a height fitter that rewrites `canvas.json` and `$preview`.

**How to apply:** for any multi-artboard canvas, run lint + preview, LOOK at the PNGs, run fit, republish. Keep imported parts' helmets to the font link and `body{margin:0}`. Logos: outline wordmarks with fontTools (`logos/make_logos.py`), since an SVG in `<img>` cannot load a webfont.

Related: [[school-design-programme]]

**Frame-size trap (7-8 Oct 2026):** `preview.py` renders a REGISTERED board at the frame size in `canvas.json`, not at its `$preview.height`; a board that grew is cropped in `v2/preview/<Name>.png` (footer hidden) and lint says "$preview differs from frame". Sub-agents are told not to touch `canvas.json`, so the coordinator must raise the frame (or run `fit.py`) and place new boards ("file X is not a board" until then). Agents checked growth with a direct headless Chrome full-page screenshot. Related: `--dump-dom` scrollHeight often printed nothing, so heights came from PNGs; a full disk made `preview.py` print success but leave the old PNG (check the PNG timestamp); a session restart wiped the lane scratchpad (`/tmp/claude-1000/...`), so work already on disk is the only state and generator scripts must be rebuilt; importing an earlier generator module re-ran it and overwrote two finished boards (KqGeheimInvullen, KqBeveiligdBericht), so never `import` a generator that writes on load.
