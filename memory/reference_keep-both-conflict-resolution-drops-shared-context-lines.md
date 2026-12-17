---
name: keep-both-conflict-resolution-drops-shared-context-lines
description: "Resolving an append-append conflict by 'keep both sides' (a regex over the markers) silently drops lines git treated as shared context: a trailing '}' and a leading '/*' banner (portaliq site-theme.css, 5 Dec 2026). An unanchored '=======' pattern also matches inside comment banners."
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: 2596028d-e569-4410-9053-b80d05c0d374
  modified: 2026-12-05T15:53:15.589Z
  visibility: public
---

On 5 Dec 2026 two portaliq PRs both appended a section to the end of `css/site-theme.css`. I resolved the conflict with the usual "keep both" regex (`<<<<<<< … ======= … >>>>>>>` → side A + side B). It went wrong twice:

1. **The pattern was not anchored.** `=======\n` matched the end of a comment banner line (`/* ====…====`), so the first side was cut early. Use `(?m)^=======\n` and anchor `^<<<<<<<` / `^>>>>>>>` too.
2. **Keep-both still lost lines.** Both sections ended with `}` and started with `/*` plus ` * ====` banner lines, and git aligned those as context common to both sides, outside the conflict block. Concatenating the two sides then dropped the first section's final `}` and the second section's comment opener. Braces came out 570/569.

**How to apply:** after any keep-both resolution, verify rather than trust it: count `{`/`}` and `/*`/`*/` (balanced), check `git diff <each side>` shows no removed lines, and compare the result with "base side + the other side's appended part". The log lines in kvk-demo/state that resolve log conflicts with the same regex are fine, because log lines never contain a banner, but anchor them anyway. Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]]
