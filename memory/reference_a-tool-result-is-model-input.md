---
name: a-tool-result-is-model-input
description: An unbounded tool result is a context bomb; cap it, mark the cut in band, and give the model a way to read the rest
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  visibility: public
---

🔴 **A tool result is model INPUT, so an unbounded one is a context bomb.** 2026-09-23: a `github_get_file` with no cap handed an agent a 22 kB component and a 9 kB helper; the next turn spent its whole output budget reasoning and returned **no content at all**. LLPhant reports that as `content ?? ''`, so the step's answer was an empty string with nothing saying why.

🔑 **Three properties a cap needs, learned by getting each wrong first:**
- **Cut on a CHARACTER boundary** (`mb_strcut`, not `substr`). The result is JSON-encoded for the model and `json_encode` fails on invalid UTF-8, so a byte-wise cut through a multibyte character loses the WHOLE result, not one character.
- **Say it in band, and count the marker AGAINST the cap.** A sibling `truncated` key is lost by anything that logs or re-embeds only the content. A result that exceeds the cap while announcing the limit is the limit lying about itself.
- **Provide an `offset`.** Without one a large file is not trimmed, it is UNREACHABLE past the cut: calling again returns the identical slice. Measured: an agent correctly told a file was truncated refused to rewrite it and left the feature unwired, which was the right call and a dead end.

🔑 Name the units honestly. `MAX_FILE_CHARS` counting bytes misleads the one consumer it exists for: told "14000 of 16001" about an 8001-character file, a model concludes it holds most of it when it holds under half.

🔑 The marker earns its place: told `truncated: true`, an agent **refused to reconstruct the file from the fragment**. Without it, it would have rewritten the file from what it was shown and silently deleted everything past the cut.

Related: [[an-agent-handed-an-empty-value-invents-one]].
