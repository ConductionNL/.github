---
name: blog-write-skill
description: "Pointer to the hydra blog-write skill — codifies Ruben's blog voice for both Conduction docs sites and rubenlinde.nl; replaces an older Dutch write-blog slash command"
metadata:
  node_type: memory
  type: reference
  originSessionId: d08372cd-9dd8-4bfc-b158-fe17f4da3cb6
  hub: hub_business
  visibility: public
---

The canonical home for blog drafting in Ruben's voice is `hydra/.claude/skills/blog-write/`. Use it for any "write a blog about X" / "schrijf een blog over Y" request.

**Default output language is English.** Switches to Dutch only on explicit request or when the topic is clearly Dutch-only (rubenlinde.nl `platform-ai-en-overheid/` category, pieces aimed exclusively at gemeenten, etc.).

**Three mandatory research rounds before drafting:**
1. Landscape — broad WebSearch + WebFetch on top results, reflect on what story is emerging
2. Depth — chase load-bearing sources, steel-man counterarguments, name-check people/incidents
3. Validation — fact-check claims, pin every statistic to its original source, confirm metaphor, generate footnote-ready citations
Between rounds: write out reflections. After Round 3: confirm refined thesis + sources + counterargument + metaphor with the user before drafting.

**Drafting is collaborative — section-by-section sparring (Step 5):**
- 5a Opening (hook + anchor + metaphor) → offer alternatives, spar, iterate
- 5b Middle (evidence + flip + reframe) → offer alternative pull-quote lines, flag counterargument handling, push on flip-bluntness
- 5c Close (action + landing) → offer alternative one-liner stacks, verify action steps are real
- 5d Stitch → assemble + final read-aloud pass
Never deliver a full draft in one shot.

**Post-completion self-improvement (Step 9, mandatory):**
After the file is written and quality is run, look back at the conversation and propose specific edits to the skill files (which file, which section, what change, why, confidence level). The writer approves/rejects each. If nothing surfaced, log it as a clean run explicitly. This is how the skill compounds — every completed post sharpens it for the next.

**What it covers:**
- Persona ([persona.md](../../../nextcloud-docker-dev/workspace/server/apps-extra/hydra/.claude/skills/blog-write/references/persona.md)) — Ruben as founder of Conduction. Audience = technically literate readers in and around government IT + open source ecosystem (primary cultural anchor: Dutch overheidswereld; expanded reach via English: European OSPO leads, FOSDEM-going gov devs, DINUM, OpenForum Europe).
- Voice patterns ([voice.md](../../../nextcloud-docker-dev/workspace/server/apps-extra/hydra/.claude/skills/blog-write/references/voice.md)) — 14 named moves with English-first templates and real Dutch source quotes from rubenlinde.nl as off-limits reference. Includes thesis-first hook (4 variants), honesty pivot, hypocrisy reveal, "that's not X, that's Y" reframe, urgency frame, responsibility flip, archetype-person, numbered evidence stack, slogan twist, closing one-liner stack, etc. Escalation Arc (5-phase structure) for long-form opinion posts. Recurring themes section.
- AI-tell blocking ([style-sweep.md](../../../nextcloud-docker-dev/workspace/server/apps-extra/hydra/.claude/skills/blog-write/references/style-sweep.md)) — 24 categories. Language-specific subsections (Dutch filler words, Dutch "maar"-afbreekt rule, Dutch heading capitalisation) apply only when output is Dutch.
- Design-system enrichment ([design-system.md](../../../nextcloud-docker-dev/workspace/server/apps-extra/hydra/.claude/skills/blog-write/references/design-system.md)) — DetailHero, PullQuote, Outcomes, HexCard, etc., scaled by post length
- Two output modes: Conduction sites get `.mdx` + components; rubenlinde.nl gets `.md` + admonitions

**Replaces:** an older Dutch `write-blog` slash command (likely `.claude/commands/write-blog.md` in one of the repos — exact location not yet confirmed). The old command's good ideas are ported (Escalation Arc, opening-style variants, footnote format, `<!--truncate-->`, Dutch heading sentence-case, "maar" rule, `npm run quality` step); the bad ones are dropped (mandatory-5-questions, batched-clarifying-questions structure, explicit outline-proposal phase).

**Do not reinvent the voice rules in conversation.** Read voice.md before drafting; run style-sweep.md before showing the user.
