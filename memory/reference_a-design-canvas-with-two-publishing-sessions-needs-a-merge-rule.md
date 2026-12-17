---
name: a-design-canvas-with-two-publishing-sessions-needs-a-merge-rule
description: Two sessions published to the Zuiddrecht canvas at once (07 Oct); every publish was refused until I read the newer file and re-applied my delta; the coordinator owns canvas.json and sub-agents write only new boards
metadata:
  node_type: memory
  type: reference
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-07T08:08:18.192Z
  hub: hub_agent-orchestration
  visibility: public
---

On 07 Oct the Zuiddrecht canvas (RGoQb1XzZhEyxSJDqF1fhR) had two writers: this session (rows, components, agent waves) and another Claude session applying Ruben's decisions (notes "Besluit Ruben: …", "Rapportages in de uitklap van Geavanceerd", MijnMenu, Dossiers). Four publishes in a row were refused with "someone has since replaced it".

What worked:
- The refusal names the files. `read` each one into a `remoteN/` folder, diff against mine. If I did not touch the file since my last publish, take theirs. If I did, re-apply THEIR delta onto MY file (their change is usually one decision; mine are structural).
- `canvas.json`: keep MY row layout (rows.json is the definition, a script re-lays everything), but copy their notes and their board titles over before publishing.
- Sub-agents (Opus) write only new `.dc.html` files and never canvas.json; the coordinator registers boards and re-lays rows. Rule changes from Ruben mid-wave go to every running agent by SendMessage, and I apply them in place to files already on disk with one scripted pass (exact-substring replace, counted).
- `preview.py` used to KeyError on an unregistered board; every agent then wrote its own patched copy. Fixed: it now falls back to the file's `$preview`.

**How to apply:** before a canvas round, `read` canvas.json; after every refusal, merge, never resend. Keep one `rows.json` as the layout source. Tell Ruben a second session is writing. Related: [[a-design-canvas-belongs-to-the-account-that-made-it]], [[design-canvas-artboards-need-a-local-render-check]].
