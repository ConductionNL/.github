# Brief: harvest learnings from old prompt history and Cowork sessions into the memory graph

S = /tmp/claude-1000/-home-rubenlinde-nextcloud-docker-dev-workspace-server-apps-extra/a754bd16-2dbe-4179-9f48-df8be1d4901c/scratchpad/sessions2
M = /home/rubenlinde/.claude/projects/-home-rubenlinde-nextcloud-docker-dev-workspace-server-apps-extra/memory

Your files (listed in your prompt) are in `$S/extract/`:
- `prompts-YYYY-MM.md`: Ruben's own prompts to Claude Code from `~/.claude/history.jsonl`, with timestamp and project folder. Claude's replies are NOT in them. Most prompts are task requests; the value is in Ruben's rules, corrections ("no, don't…", "always…", "never…"), decisions, preferences, recurring frustrations, and durable facts he states (names, URLs, where things live, how the business works).
- `cowork-*.md`: Claude desktop agent-mode conversations (USER and CLAUDE turns).

These are 2 to 10 months old. Read every file completely (in chunks).

## What counts as a learning
Keep only what a future session needs and cannot get from the code, git history or CLAUDE.md:
- a rule, preference or decision Ruben gave, with its why (feedback);
- a durable fact: business context, people's roles, where something lives, external references;
- a trap or non-obvious behaviour, if the prompt makes it clear.
Skip task requests themselves, one-off chatter, and anything already covered.

AGE MATTERS: a rule from January may have been replaced since. If current memory says something different and newer, the newer one wins: skip the old one, unless it adds context; never write a memory that contradicts a newer rule without saying so. Date every new memory with the prompt's date.

PRIVACY: only work learnings. Skip anything about Ruben's personal life, health, finances, family or private legal matters, even if it shows up in a work folder. Never copy secrets (tokens, passwords, keys).

## Check memory first, every time
`cd $M && python3 tools/memory_graph.py find <2-4 distinctive words>` ranks existing memories (try a second phrasing too). `show <slug>` gives a path; read the top hits.
- Covered → skip.
- Covered but materially extended or corrected → do NOT edit; append a proposal to `$S/updates/<your-label>.md`: `## <slug>` then the exact text to append.
- Not covered → write a NEW leaf file in M:

```
---
name: <slug>
description: "<one sentence stating the claim; this is what `find` ranks>"
metadata:
  type: <reference|feedback|project>
  node_type: memory
  hub: <hub slug from $S/hub-catalogue.md>
  harvested_from: <extract file name>
---

<the fact or rule, 3-15 lines, concrete, with absolute dates>

**Why:** <feedback/project>
**How to apply:** <feedback/project>

Related: [[slug]]  (only slugs `show` resolves)
```
File `M/<type>_<slug>.md`; the slug must not exist yet (`show` prints `not found`). No em-dashes in new text.

## Hard rules
- In M only create new leaf files. Do not edit existing files, MEMORY.md or hubs; do not run normalize, members or assign. Read-only tool commands are fine.
- Delete nothing. Never pkill/killall or rm -rf.
- If a value you need is empty or unclear, say so; do not invent.
- Before finishing, check every file you created: name equals the filename slug, hub is in the catalogue, every [[link]] resolves via `show`.

## Final message (short)
Per file: learnings found / covered / new / proposals; new slugs with hub; proposals file path and count; anything skipped for privacy (topic only, no detail) or left undecided.
