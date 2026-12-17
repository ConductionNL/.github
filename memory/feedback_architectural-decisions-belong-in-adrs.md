---
name: architectural-decisions-belong-in-adrs
description: "App-specific architectural decisions (load-bearing design rules other devs/agents must follow) belong in the app's openspec ADR folder, not in private project memory"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 52d0141b-49b2-4aa2-a395-82e3dc9c8f40
  hub: working-style
  visibility: public
---

When a design conversation produces a load-bearing architectural decision specific to an app, write it as an **ADR** in `{app}/openspec/architecture/adr-{NNN}-{slug}.md`. Project memory should be a one-paragraph pointer to the ADR, not a copy of the reasoning.

**Why:** Called out by the user 2026-05-15 during the openbuilt nav-entry design session — I initially drafted "use OpenRegister files-attached-to-object for app assets" as a `project_*` memory. Memory is private to my workspace, not versioned, not reviewed; an ADR is checked into the app repo, visible to teammates and future agents, and reviewable via PR. Putting architectural decisions in memory hides them from everyone who isn't me. The opsx convention already says ADRs are the home for "decisions unique to this app" — see `{app}/openspec/architecture/README.md`.

**How to apply:**
- If a fact I'm tempted to save fits the template "when designing X in this app, you should Y because Z" — that's an ADR, not a memory. Write the ADR first.
- Per-app ADRs: `{app}/openspec/architecture/adr-{NNN}-{slug}.md`. Org-wide patterns that span multiple apps: hydra `.claude/openspec/architecture/adr-{NNN}-*.md` (numbers 001-015 are taken).
- The memory entry that remains should be ~5 lines: name the ADR, link to it, and state one line about how to apply it. The rationale lives in the ADR.
- Distinguish architectural decisions (→ ADR) from operational facts (→ memory): "icon assets live as OR-attached files" is architectural; "openbuilt's dev container is at localhost:3000" is operational.
- Existing `project_*` memories that look like ADRs in disguise are candidates to convert — don't sweep them all at once, but when one is touched, convert it.
