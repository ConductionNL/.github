---
name: word-com-from-wsl-renders-docx
description: "To render or check a .docx from WSL, drive Windows Word over COM with powershell.exe (LibreOffice here has no Writer); never Quit a Word you did not start, and a read-only open exposes damage a normal open silently repairs"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  originSessionId: 0a03c4cf-5025-4cdf-924f-b49378c87b33
  modified: 2026-12-14T11:56:12.958Z
  visibility: public
---

LibreOffice on this box has no Writer (only core/draw/impress), so `soffice --convert-to pdf` fails on any .docx with "source file could not be loaded". Render through Windows Word instead: a .ps1 in `C:\Users\ruben\AppData\Local\Temp\jp\` that does `New-Object -ComObject Word.Application`, `Documents.Open`, `ExportAsFixedFormat(out, 17)` (add `..., 0,0,1,1, 7` for a with-markup export), run via `powershell.exe -File`. (14 Dec 2026, jaarplan 2027.)

Traps:
- **`New-Object Word.Application` can attach to Ruben's own running Word.** An unconditional `$w.Quit()` would close his open documents. Only quit when `$w.Documents.Count -eq 0`. Check first with `tasklist.exe /FI "IMAGENAME eq WINWORD.EXE" /V`.
- **Never set `$w.Visible = $false` either.** On an attached instance it hides Ruben's own Word window. Check afterwards with `[Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application').Visible`.
- **Look at the render, not just the validator.** `validate.py` passed while inserted images were clipped to a thin line (the CND body style has an exact 16 pt line height, so an image paragraph needs `w:line="240" w:lineRule="auto"`), and while inserted table headers were navy on navy (the header run's `rPr` holds the bold and the white colour; copy it, do not take the "plain" run).
- **A normal open silently repairs a damaged file and drops what it could not read.** My comment replies vanished from the PDF with no error; opening read-only (`Documents.Open(path, $false, $true)`) surfaced "Het bestand is mogelijk beschadigd". Verify with a read-only open plus `Comments.Count` / `Revisions.Count`, not by looking at the PDF. See [[the-instrument-answers-about-something-adjacent]].
- **WSL interop flakes:** every Windows exe fails with `UtilAcceptVsock:271: accept4 failed 110` for minutes at a time. Retry with a background `until cmd.exe /c ver` loop; do not read it as Word failing.
- Duplicate `w:commentReference` ids (euro-office puts two comment references in ONE run; copying that run duplicated them) is what made Word call the file damaged. The docx skill's `validate.py` did not catch it.
