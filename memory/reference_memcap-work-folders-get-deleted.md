---
name: memcap-work-folders-get-deleted
description: A ~/memcap-work folder can vanish (deleted by another session's disk cleanup); keep anything that matters committed in a repo
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

On 2026-10-06 the whole `~/memcap-work/ds-connext-film-review/` folder (the film bible, renders, stills, storyboard pages, build-all.py, page and stills scripts) was gone, with free disk at 4 GB and other sessions cleaning up. The six film clones next to it survived because they are git clones.

The bible was rebuilt from a subagent transcript that had read it in full (`~/.claude/projects/<project>/<session>/subagents/agent-*.jsonl`: search tool results for the text), plus the rounds appended afterwards, and committed as `preview/films/BIBLE.md` in `~/memcap-work/ds-connext-film` (629e3b4).

**How to apply:** a ledger, rule file or decision log that a programme depends on lives in a git repo (committed, ideally pushed), not only in memcap-work. When a memcap-work file is missing, search the session and subagent transcripts before declaring it lost. Related: [[the-session-scratchpad-does-not-survive-a-wsl-restart]].
