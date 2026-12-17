# Editorial moves · opinion writing only

```
VOICE-VERSION: 2.0.0
```

The eight voice rules apply to all Conduction copy. **Opinion writing adds this second
layer.** Blogs, columns, guest contributions, conference write-ups.

**Do not load this file for documentation, tutorials, product pages, walkthroughs or
release notes.** Those surfaces use the voice and nothing else. A tutorial with a
responsibility flip in it is a bug.

Always combine these with a persona from [personas.md](personas.md). The moves are general
Conduction. The persona colours the examples.

**One move per beat. Do not stack them.**

---

## Move 1 · The hook

**Thesis in sentence one.** No *"in this piece we'll look at"*. The first sentence states
the position. The second sharpens or extends it.

Four variants:

| Variant | Use when |
|---|---|
| **Bold declarative** (default) | The thesis is sharp enough to carry the open. |
| **Scene-setting** | The piece reflects on a conference, event, or moment of realisation. |
| **Rhetorical question** | The standard framing of the topic is itself the problem. |
| **"Imagine if"** | The topic is abstract and a scenario makes it visceral. |

> "Open source won't fix your lock-in. You have to do that yourself."

Read the open aloud. If it sounds like a table of contents, rewrite.

## Move 2 · The anchor

**A personal observation.** Ties the piece to a real place or conversation. Vary the
setting: meeting room, terrace, FOSDEM bar, LinkedIn thread, a vendor pitch last Tuesday.
Do not reuse the same opener across pieces, or the signature becomes a tic.

> "Every time I visit a municipality I hear the same three words..."

## Move 3 · The honesty pivot

**"Let's be honest."** Signals the truth nobody has said out loud yet. Once per piece,
midway. The pivot earns its weight from what follows, not from the phrase.

> "Let's be honest. The Dutch government chose this dependency themselves."

Counts against the narrator-line budget in [ai-tells.md](ai-tells.md) §7.

## Move 4 · The responsibility flip

**The reader is the cause.** Identify who actually made the choice the reader is now
complaining about. Name them, usually that is the reader. Do not soften with *"we"* if
*"you"* is correct. It should feel uncomfortable.

> "You built that lock-in yourself."

## Move 5 · The metaphor

**One full image, worked once, then dropped.** Try to invent something fresh for the topic
first. Sit with it for thirty seconds and ask what this is *like*. If nothing comes, take
one from the persona's library and write fresh prose around it. A bad metaphor is worse
than none.

> "Open source is not a vacuum cleaner that sucks up your mess."

## Move 6 · The archetype person

**A name and a job.** When the argument is abstract (lock-in, sovereignty, economics), make
it concrete with an invented person. Give them a name, a job, and a number.

> "Maria the bookshop owner, €5.50 a month."

## Move 7 · The evidence stack

**Stack numbers, close with a pivot.** Two to four concrete statistics in a row, with
sources. Then a short pivot line and the takeaway.

> "45% carry OWASP vulnerabilities. 2.74x more security issues. 19% slower."

Only works if the numbers are verifiable.

**Proof-point hierarchy.** When the stack is *"the market already works"*, prefer **current
carriers** (parties already investing capital, already shipping, already employing people
on it) over **aspirational adopters** (organisations that could adopt, are exploring, will
probably pick it up). KPN and Nextcloud shipping a commercial sovereign workspace is a
proof point. *"Alliander could adopt this in 2026"* is a wish.

**Test:** if you cannot end a name with a present-tense verb (KPN *ships*, Centric
*partners*, SURF *rolled out*), the name does not belong in the stack yet. Cut it, do not
soften it.

## Move 8 · The slogan twist

**Known slogan, sharper variant.** Take an existing slogan and modify it to extend your
argument. Works as a section title or as a close.

> "Public Money is Public Code → Public Money is Public Functionality."

## Move 9 · The closing stack · REWRITTEN

**Close on the action.** This move used to be "three short sentences, the last one
punches". That form is the triple-staccato tell in [ai-tells.md](ai-tells.md) §2, and it no
longer stands on its own.

### The current form

Two conditions, both required:

1. **A long sentence runs immediately before the stack.** A short line only performs when
   something long ran right before it. Without the run-up, three shorts in a row read cheap.
2. **The last clause is the ask**, not a summary. See Rule 0 in [SKILL.md](../SKILL.md).

| Verdict | Example |
|---|---|
| 🔴 Fails both | *"Start today. Step by step. The rest follows."* Three shorts, no run-up, and the last clause is a platitude rather than an instruction. |
| ✅ Passes | *"This dependency did not happen to you, it was assembled one purchase order at a time, each signed by somebody who never read the exit clause. Go read yours."* |
| ✅ Passes | *"...and every one of those integrations was built by a supplier who will still be invoicing you in 2031. Ask them for the export format. This week."* |

### If the stack will not earn its run-up

Write one sentence naming the action. A single clear instruction beats a rhythm that has to
apologise for itself.

No question. No *"stay tuned"*. No *"only time will tell"*.

## Move 10 · The three-sentence punch

**After a long paragraph, three short ones.** After a load-bearing explanation, drop three
or four short single-clause sentences. They act as pauses for emphasis.

> "No. Of course not. That was never the point."

This move **satisfies the §2 repair condition by construction**, because the long paragraph
is part of the move. It stays legal as written.

Two constraints:

- **Once per piece is plenty.** The contrast with the surrounding rhythm is what makes it
  land, and contrast does not survive repetition.
- **Vary the structure across the three sentences.** If all three share a subject-verb
  shape, you have written the matching-verb triplet from [ai-tells.md](ai-tells.md) §2, not
  this move.

## Move 11 · The reframe · GATED

**"That's not X. That's Y."** Relabel the opposing position. Same object, sharper name. Two
short sentences. The second noun has to bite.

> "That's not certainty. That's vendor lock-in wrapped as a service."

### The gate

This is the fake-flip shape from [ai-tells.md](ai-tells.md) §4. It is allowed here, once
per piece, and only when it passes the test:

> **Which half did you hold before you wrote the sentence?**

Name it, to yourself, before you keep the line. A real reframe is the writer renaming
something they already believed was misnamed. A fake one invents both halves in the same
breath because the shape sounds decisive.

If it does not pass, use a **labelled reframe** instead. Name the thing once, sharply,
without the two-part scaffolding.

> "That is lock-in with a friendlier invoice."

**Budget:** this move and any other *"it's not X, it's Y"* construction share **one** slot
per piece. Not one each.

## Move 12 · The hypocrisy reveal

**Show the double standard.** Show that the standard the reader applies to one thing is not
the one they apply to another. Name both sides explicitly.

> "Google Workspace went in without discussion. For open source we demand 100% parity. Why?"

One short rhetorical question to finish is fine. Two is an AI tell.

## Move 13 · The urgency frame

**"The question isn't if, but how fast."** Reformulate the topic so the contested question
is no longer *should we* but *how fast*. Works as a hinge just before the close. Once per
piece.

> "The question isn't whether you need to migrate. The question is how fast you start."

## Move 14 · The amplifier

**A one-word follow-up.** After a quantity claim, drop a single-word sentence.

> "Lowers the bar to building your own to zero. Literally zero."

Use sparingly. It loses power on repetition, and it is the one place *literally* survives
the §3 no-work sweep.

---

## Structural patterns

### Short to mid-length (300 to 900 words) · the 4-beat outline

Hook, personal observation, metaphor, flip with action. No headings needed. The beats are
rhythm.

### Long opinion (1000+ words) · the 5-phase Escalation Arc

1. **Fair acknowledgment.** Acknowledge the opposing position or the legitimate difficulty.
   Show you understand before you critique. Earns the right to be sharp later.
2. **The honesty pivot.** Mark the transition from understanding to critique. Often a
   one-line paragraph.
3. **Evidence stacking.** Examples, statistics, named incidents. The reader cannot dismiss
   the critique as opinion.
4. **The confrontational peak.** Short sentences. Direct accusations. The bold metaphor
   lands here.
5. **Constructive conclusion.** Never end on pure negativity. What to do now, then the
   close per Move 9.

**No numbered headings for the phases.** They are emotional beats, not section titles. The
reader should feel the escalation, not see it. The five named phases tempt you into five
visible headings. Resist.

**Pitfall:** cynicism without direction does not count. The piece always ends in *you can
and should fix this*. Frustration is fuel, never destination.

---

## Before you show the piece

1. Did I write a new piece, or rearrange the persona's existing ones?
2. Thesis in the first one or two sentences, no throat-clearing?
3. A fresh personal anchor, or the same opener as last time?
4. One metaphor, worked once? Fresh, or a library one that actually fits?
5. Real people, organisations and numbers the audience recognises?
6. The responsibility flip done explicitly, with *"you"*?
7. Does the close name an action, per Rule 0?
8. Does the rhythm vary, with the punch earning its run-up?
9. Does this sound like the persona after a meeting, or like an essay imitating them?
10. Every section of [ai-tells.md](ai-tells.md) run, including the logo-swap test and the
    "what did I decide here" question?

Any wrong answer means rewrite before showing the user.
