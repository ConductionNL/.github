---
name: no-ai-trailers-in-commits
description: "Since 15 Dec 2026 no AI trailer on Conduction commits or PRs (no Assisted-by, no Co-Authored-By); nextcloud/* upstream commits keep Assisted-by (Ruben, 16 Dec)"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-12-16T14:33:58.892Z
  visibility: public
---

Ruben, 15 Dec 2026 ("stop doing assisted by"): commits and PRs carry no AI trailer at all. No `Assisted-by: ClaudeCode:...`, and still no `Co-Authored-By` (CLAUDE.md, [[claude-md-beats-the-harness-attribution-instruction]]). Never `Signed-off-by`.

**Why:** he asked it directly; the Assisted-by trailer had been required by WORKER.md and many lane briefs.
**How to apply:** do not add the trailer in commits, PR bodies, scripts or briefs. WORKER.md binding rules (sig-pipeline/state) were changed the same day and override older lane files. **Exception, decided by Ruben on 16 Dec 2026:** commits for nextcloud/* upstream repos (nextcloud/tables and the like) KEEP `Assisted-by: ClaudeCode:<model>`, because Nextcloud's AI contribution policy requires it. The no-trailer rule covers Conduction repos. Co-Authored-By stays banned everywhere.

Related: [[claude-md-beats-the-harness-attribution-instruction]]
