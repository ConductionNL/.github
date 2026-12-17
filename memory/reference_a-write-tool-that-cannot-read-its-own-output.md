---
name: a-write-tool-that-cannot-read-its-own-output
description: "docudesk editDocument reported '5 anchors applied' while writing a .docx its own readDocument returns blockCount 0 for — the file held 5 <w:p> and visible text, so the reader was fine and the WRITER corrupted it; isolated with an untouched control file"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-17T10:53:53.561Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

🔴🔥🔥 **A WRITE TOOL THAT CANNOT READ ITS OWN OUTPUT — AND REPORTS SUCCESS.**

`docudesk.editDocument` wrote a `.docx` and answered *"5 anchors applied, new
version ebeb03fa…"*. One line of five had landed, and `docudesk.readDocument`
then returned **`blockCount: 0`** for that file.

Ground truth from the bytes on disk: **5 `<w:p>` elements and the visible text
"Quotation"**. So the file was not empty and the READER was not broken — the
WRITER produced a package the codec's own scanner cannot span.

## Isolating it took one control

| file | ever written by `editDocument`? | `blockCount` |
|---|---|---|
| 25151 | no | **8** |
| 25335 | yes | **0** |

🔑 **The control is the whole diagnosis.** "readDocument returns 0" is equally
consistent with a broken reader and a corrupt file; reading a file the writer
never touched separates them in one call. Without it the obvious move is to go
debug the reader, which is fine.

## Why it is terminal, not cosmetic

Every edit **anchors to an existing block**. A file that reads as zero blocks has
no anchor to replace, insert after, or delete — so **once corrupted, an agent can
never write to that document again.** The tool destroys the document and reports
success in the same call.

## The shape to remember

🔑 **ROUND-TRIP IS THE TEST FOR ANY WRITER**: write, re-read, assert the content
matches. A writer verified only by its own return value is unverified — that
return value is exactly what lied here.

🔑 **A COUNT OF EDITS SUBMITTED IS NOT A COUNT OF EDITS APPLIED.** "5 applied" for
one applied edit is what hid this. Report per-edit outcomes.

⚠️ **The agent caught it, I did not.** It wrote the file, read it back, saw the
disagreement and refused to claim success — twice in the same session it declined
to invent data rather than paper over a broken tool. When a model says a tool is
broken, check the tool before assuming the model is confused; in this session
three of its complaints (`search_objects` TypeError, tool `input_schema` invalid,
this) were all real defects.

See [[gate-helper-writes-a-log-not-an-exit-code]],
[[annotation-only-schema-change-never-deploys]].
