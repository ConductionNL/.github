---
name: a-design-canvas-belongs-to-the-account-that-made-it
description: "After the 05 Oct account switch the Zuiddrecht canvas read as \"outside your organization\" and every publish was refused; the fix was a new canvas from the current account (07 Oct)"
metadata:
  node_type: memory
  type: reference
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-07T07:26:49.057Z
  hub: dev-environment
  visibility: public
---

The Zuiddrecht design canvas https://claude.ai/artifact/QaVhkmB26mfFGJs8VWUDRF was published by the account the session ran as before the 05 Oct switch. From the new account (a worker account) a `read` returns "created outside your organization" and every publish is refused, so two days of fixes sat unpublished in `~/memcap-work/zuiddrecht/project`.

Resolution (Ruben, 07 Oct): a NEW canvas from the current account, https://claude.ai/artifact/RGoQb1XzZhEyxSJDqF1fhR (same title "Zuiddrecht theme"), source `~/memcap-work/zuiddrecht/v2/project`. Uploaded assets do not carry over either: the four logo SVGs were re-uploaded and their `/_blob/` ids repointed in every artboard. The old link stays as it was.

**How to apply:** before a canvas round, check the canvas is in `Artifact list` under "(mine)"; if a read says "outside your organization", stop and ask whether to fork, never keep editing the local copy "for later". Keep the local `project/` folder as the source of truth, and run `~/memcap-work/school-design/{lint,preview,fit}.py` on it before publishing ([[design-canvas-artboards-need-a-local-render-check]]). Icons on workplace boards are `@mdi/js` paths (what nextcloud-vue ships), extracted into `v2/mdi.json`.

Related: [[school-design-programme]]

**Sequel (07 Oct, after a WSL crash):** the laptop reset switched the signed-in Claude account again (context said `userEmail: <a worker account>`); publishing to the canvas failed with the misleading error "an Artifact's page must be .html, other files publish only to an Artifact created from an Artifact type: pass that Artifact's url (you must be able to edit it)". That error means NO EDIT RIGHTS, not a format problem. Ruben invited the wrong address first (a near-miss spelling). Fix: read `userEmail` from the session context and ask Ruben to invite exactly that address as editor; `list scope:shared` showing the canvas proves a view share only. Keep registering locally (canvas.json + rows.json) while waiting; one publish catches up.

**08 Oct:** forked AGAIN to https://claude.ai/artifact/5NkFW28vZUUij43xzxHg5a (owned by another worker account). An editor role across Claude organizations (separate Max accounts) does NOT let the tool write: the read header never says writer and the publish error is the misleading .html one. Rule: the canvas must be OWNED by the signed-in account, else fork (type_url QKN21svewxgyPb6SYRqWnd, re-upload the 4 SVG assets, publish in batches of at most 255 files).

**Hard limit (08 Oct):** one Design canvas holds at most 512 files (type files included), so about 490 artboards. The Zuiddrecht design is split: deel 1 https://claude.ai/artifact/5NkFW28vZUUij43xzxHg5a (huisstijl, werkplek, portaliq, dossiq, pipelinq, algemeen), deel 2 https://claude.ai/artifact/QAAxpcsFKBCvDUGbQbwtCa (opencatalogi, learniq, decidiq, thematiq, buildiq, keepiq). Each canvas has its own asset ids; shared components are copied into deel 2 (v2/project2/). Removing files is a publish that maps each path to null, with overwrite_unread listing those paths; at most 255 files per call.
