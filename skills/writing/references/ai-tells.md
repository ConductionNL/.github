# The AI-tell sweep

```
VOICE-VERSION: 2.0.0
```

Run every section against the draft before anyone sees it. In REVIEW mode, run every
section against the text you were given.

The goal: a reader who has read a hundred AI-generated pieces should not be able to
point at a single tell in this one.

**Language-specific sections** (§3b, §4b, §7b) apply only to Dutch output. For English,
skip them and run the rest.

---

## The six that cost the most

Sections 2, 3, 4, 5, 8 and 9 below are the expensive ones. They come from a working
copy chief who reads a few hundred AI-drafted emails a week and catches the same six
things over and over. The diagnosis is worth keeping in front of you while you sweep:

> AI never hands you anything bad enough to catch. It hands you the average version of
> every line, and average does not show up as a problem until you read six months of it
> back to back.

Everything else in this file is hygiene. These six are why the writing has no pulse.

---

## §1 · Punctuation

### Em-dashes

Search for `—` (U+2014) and `--`. Conduction strips them fleet-wide. Replace each with:

- a comma, if the pause is light
- a period, if the pause is hard
- a colon, if it introduces a list or a definition
- a rewrite, if the em-dash was holding together two clauses that should be one sentence

Hyphens in compounds (`open-source`, `step-by-step`, `read-aloud`) are fine. En-dashes
(`–`) are fine in numeric ranges only.

### Colons as sentence-glue

AI overuses colons to set up explanations. *"Here's why: the system is broken."* *"The
reason is simple: nobody owns it."* A few are fine. If every other sentence is
colon-glued, cut most of them.

### Title Case

Sentence case in every heading, English and Dutch. Only the first word and proper nouns
take a capital. Check every `#`, `##`, `###`, and the title itself.

No colons as separators in headings unless the colon introduces a list.

---

## §2 · Fragments and staccato

**The tell:** short line. shorter line. one word. Full stops everywhere, triple commas.
It sounds cheap, and it is the loudest rhythmic signature AI has.

### The repair condition

A short line only performs when something long ran right before it.

That is the test, and it is a condition rather than a ban. Conduction writing is short
by design (voice rule 4, under 16 words), so a flat prohibition on short sentences would
be incoherent. What fails is **short after short after short**, with nothing long to
push off.

| Verdict | Pattern |
|---|---|
| ✅ Legal | A long, load-bearing sentence that carries the argument all the way to its end, and then: *"No. That was never the point."* |
| 🔴 Fails | *"Start today. Step by step. The rest follows."* Three shorts in a row, nothing long before them. |

### What to look for

1. **Three or more consecutive sentences under about eight words**, with no long
   sentence immediately preceding. Collapse or vary.
2. **The fragment-list-for-punch pattern.** Sequences like *"X. Y. Z. Q."* where each
   sentence is a bare noun phrase stacked for effect. Symptom: *"VNG sessions.
   Conference panels. Vendor demos. Position papers."* Fix: one connected sentence,
   *"everything from VNG sessions to vendor demos"*.
3. **The matching-verb triplet.** Three sentences with the same verb, varying only the
   subject: *"The room nods. The procurement people nod. The integrator nods."* The
   preserved structure is the tell. Fix: vary the verb, vary the length, or compress to
   one observation.
4. **Three-word emphasis sentences.** *"Period. Full stop."* *"End of story."* *"Game
   over."* Cut all.

### Interaction with the moves

[moves.md](moves.md) Move 10 (the punch after a long paragraph) satisfies the repair
condition by construction and stays legal. Move 9 (the closing stack) does not, and has
been rewritten. Read the move before you use it.

### Rhythm check

Read each paragraph aloud. If every sentence is the same length, rewrite.

Watch especially for the **balanced-essay rhythm**: three medium sentences per paragraph,
each around 18 to 22 words, every paragraph the same shape. Break it. A paragraph can be
one sentence. The next can be five.

---

## §3 · Words doing no work

**The tell:** *finally*, *actually*, *simply*. Good writers use them sparingly. AI drops
one into every third sentence for texture. **Pull them out and the line says exactly what
it said with them in.** That is the test: delete the word, reread the sentence. If nothing
changed, the word was decoration.

This one bites documentation hardest. *"Simply click Apps"* is not friendlier than *"Click
Apps"*, it is longer, and it quietly tells a stuck reader that their problem is easy.

### The no-work list

`finally` · `actually` · `simply` · `just` · `really` · `very` · `quite` · `basically` ·
`essentially` · `literally` (outside moves.md Move 14) · `of course` · `obviously` ·
`clearly` · `naturally`

### Cadence fillers

*Honestly,* · *Crucially,* · *Importantly,* · *Notably,* · *Interestingly,* · *That said,* ·
*To be clear,* · *To be fair,* · *Look,* · *Make no mistake,* · *Needless to say,* ·
*Without a doubt,* · *Suffice it to say,* · *I'd be remiss not to mention*

### Pretentious vocabulary

*delve* / *delving* · *tapestry* · *realm* · *landscape* (meaning "field") · *nuanced* ·
*leverage* (use "use") · *robust* · *seamless* · *cutting-edge* · *state-of-the-art* ·
*holistic* · *paradigm* · *synergy* · *ecosystem-of-solutions* · *journey* (for a process) ·
*at its core* · *at the heart of* · *fundamentally*

### Summary-mode fillers

*Ultimately,* · *In essence,* · *In a nutshell,* · *By and large,* · *At the end of the day,* ·
*When all is said and done,* · *The bottom line is* · *The truth is,* · *Here's the thing:* ·
*And here's the kicker:*

### Time clichés

*In today's fast-paced world* · *In an ever-changing landscape* · *Now more than ever* ·
*In this digital age*

### Transitions

*Furthermore,* · *Moreover,* · *Additionally,* · *In addition,* · *In summary,* · *To sum up,* ·
*In conclusion,* · *To conclude,* · *The result?* · *Meanwhile,* (when filler) ·
*That being said,*

Replace with a new sentence, or with no transition at all.

### Hedging

*might* · *could* · *perhaps* · *possibly* · *somewhat* · *in some cases* · *arguably* ·
*one could say* · *I think it could be argued that*

If the piece cannot make the claim directly, the piece is not ready.

---

## §3b · Words doing no work, Dutch

**No-work words:** *daadwerkelijk* · *eigenlijk* · *gewoon* · *simpelweg* · *natuurlijk* ·
*uiteraard* · *echt* · *heel* · *even*

**Cadence fillers:** *cruciaal* · *essentieel* · *het is van essentieel belang om te
benadrukken* · *het mag duidelijk zijn* · *het spreekt voor zich* · *dat spreekt boekdelen* ·
*zonder twijfel* · *vanzelfsprekend*

**Pretentious:** *een sleutelrol spelen* · *de spreekwoordelijke X* · *de heilige graal* ·
*in het hart van X* · *in de kern* · *een wereld van verschil* · *het belang kan niet worden
onderschat*

**Summary-mode:** *in feite,* · *in essentie,* · *kortom,* · *uiteindelijk,* · *aan het eind
van de dag,*

**Time clichés:** *in deze tijd* · *in deze snel veranderende wereld* · *meer dan ooit
tevoren* · *in dit digitale tijdperk*

**Transitions:** *Bovendien,* · *Daarnaast,* · *Verder,* · *Tevens,* · *Samenvattend,* ·
*Concluderend,* · *Tot slot,* · *Dat gezegd hebbende,* · *Ten eerste / ten tweede / ten
derde* when they carry the whole structure

**Hedging:** *wellicht* · *mogelijk* · *enigszins* · *in sommige gevallen* · *je zou kunnen
stellen dat*

---

## §4 · The fake flip

**The tell:** *"it's not X, it's Y."* Also *"less this, more that"*, *"don't just X, Y"*.

It reads like somebody took a position, and nobody did, because both halves got written in
the same breath and neither one was true to anybody before that sentence started.

### The test

Before you keep a flip, answer: **which half did the writer hold before this sentence
existed?** Name it. If the honest answer is "neither, the shape just sounded good", the flip
is fake. Delete it and state one side flat.

A real reframe survives this test. *"That's not security. That's vendor lock-in dressed up as
a service."* passes only if the writer genuinely came in believing the thing is lock-in, and
the sentence is doing the work of renaming it. It fails if both halves were invented together
to fill a rhythm.

### Budget

**One per piece, maximum**, and it must pass the test above.

Track it live while drafting, not only in the post-hoc sweep. As soon as the load-bearing
flip is placed, usually at the responsibility-flip moment, every later paragraph must not
contain another one. Five flips in a draft is the AI default, and the rewrite cost is
non-trivial because each flip anchors a paragraph's rhythm. Count as you go.

### Rewrites

| Instead of the flip | Write |
|---|---|
| *"It's not about the technology, it's about the people."* | Pick one. *"The technology has been ready for six years."* |
| *"This isn't a problem to solve, it's an opportunity to grow."* | Cut it. It says nothing either way. |
| *"That's not certainty, that's lock-in."* | Keep, if the writer held "lock-in" first. Otherwise: *"That is lock-in with a friendlier invoice."* |

A **labelled reframe** is the safe substitute: name the thing once, sharply, without the
two-part scaffolding. *"Dat is verstaatlijking met een mooier woord."*

### Rule of three

The neighbouring tell. AI defaults to three parallel items separated by commas. *"It's fast,
cheap, and reliable."* *"Plan, execute, and review."* Break the symmetry: two items, or four.
Four-item lists (*"open, transparent, accountable and sovereign"*) read fine. Three is the
tell.

---

## §4b · Dutch "maar", afbreekt versus versterkt

The word *maar* has two opposite functions, and AI defaults to the destructive one.

**Forbidden, "maar" that breaks down what came before:**
- *"De motivatie is goed, maar het werkt niet."*
- *"Het project is succesvol. Maar er zijn problemen."*

**Allowed, "maar" that strengthens:**
- *"Dat klinkt subtiel, maar het is een wereld van verschil."*

**Test:** does what follows *maar* destroy what came before, or amplify a different angle on
it? If it destroys, rewrite with *toch*, *wel*, *alleen*, or drop the conjunction.
Sentence-initial *Maar* negating the previous sentence is almost always wrong.

---

## §5 · The bow at the end

**The tell:** every piece wraps up by summarising itself. One last line telling the reader
what they just read.

People close on what they want you to do next, or on whatever they could not stop thinking
about. Nobody closes a real message by recapping it.

This is **Rule 0** in [SKILL.md](../SKILL.md), and it is the most common failure across every
Conduction surface.

### The test

Delete the last paragraph. **Did the reader lose an instruction, or a recap?** If a recap,
the paragraph was a bow. Cut it and write the instruction instead.

### Closing tells to kill

- *"In conclusion,"* / *"To sum up,"* / *"All in all,"*
- *"Stay tuned"* / *"Watch this space"*
- *"What do you think? Let me know in the comments."*
- *"The future is bright"* / *"The possibilities are endless"*
- *"Only time will tell"*
- *"And that's how it works"* / *"And there you have it"*
- *"You can reopen this anytime"* as a final step, in a walkthrough
- A rhetorical-question close: *"And isn't that what really matters?"* End on a statement.
- A summary paragraph sitting right before the actual conclusion, restating the argument

### What the close should be

Per surface, see [SKILL.md](../SKILL.md) Rule 0. In every case it names a thing the reader
does, not a thing the reader read.

Cynicism without direction does not count as an ending. Criticism is welcome, sharp, direct
and named, and it must lead somewhere the reader can go. Symptoms of a failed close:

- several consecutive paragraphs of complaint with no pivot
- a close listing what is broken without listing what to do
- frustration naming a problem but no responsible party
- a "hopeless" tone, even ironic, with no constructive turn

The voice is frustrated-but-practical. Drop the *practical* and the piece is noise.

### And the hook, while you are here

Does the first sentence state the thesis? If it opens *"In this post..."*, *"Let's talk
about..."*, *"Today I want to explore..."*, *"We're going to look at..."*, rewrite. Read it
aloud. If it sounds like a table of contents, it is one.

---

## §6 · Structural tells

- **Every paragraph ends with a takeaway sentence.** Real writing leaves some paragraphs open.
- **Every section opens with a topic sentence.** Real writing opens sections lots of ways.
- **Symmetric three-section body.** Intro, section 1, section 2, section 3, conclusion. Real
  pieces are lumpy.
- **Numbered lists with three to five items in every section.**
- **Bullet points where sentences would do.**
- **Bold first word of each paragraph.** *"**Importantly,**"* Cut.
- **Every transition word followed by a comma.** *"However,"* *"Yet,"* *"Still,"*
  *"Nevertheless,"* Bury transitions inside sentences sometimes.
- **(Parenthetical clarifications) throughout.** Cut almost all.
- **Italics for emphasis** on a word that has not earned it. Real emphasis comes from word
  choice and position.
- **Bold for entire phrases.** Cut the bold, rewrite the sentence to carry the weight.
- **Emoji.** 🚀 💡 ✨ Cut all. Conduction prose does not use them. Status markers in tables
  and findings are a different thing and are fine.
- **TL;DR blocks at the top.** Cut. The first sentence is the TL;DR.
- ***Spoiler alert:*** Cut.

### Listicle and outline titles

*"Here are 5 things..."* · *"Three reasons why X"* · *"The 7 steps to..."* · *"What X means
for Y (and why it matters)"* · *"X, explained"*

Blog-platform clickbait formats. We do not use them. The thesis is the title.

---

## §7 · Narrator instructions and chummy openers

Sentences that tell the reader how to read, instead of just saying the thing.

- *"Notice what just happened there."* / *"Notice that X."*
- *"Sit with that phrase for a moment."* / *"Let that sink in."*
- *"Read that again."* / *"Read that second one twice."*
- *"Here is the detail that reframes the whole story."*
- *"Draw the lesson precisely."*
- *"It is worth being precise about why."*
- *"Here is the part that should unsettle you."* / *"Here is what changed:"* / *"Here is the
  twist:"*

The fix is almost always deletion. The sentence the narrator is pointing at can stand on its
own.

**Budget for the whole piece:** at most one honesty-pivot-class line and one
emphasis-beat-class line. The writer may cut even those.

### Chummy openers

*"Let's dive in"* · *"Let's unpack this"* · *"Let's get into it"* · *"Buckle up"* · *"Strap
in"* · *"So,"* · *"Right, so,"* · *"Okay, so,"*

Pieces start with the thesis. Not with "let's".

### §7b · Dutch narrator lines

*"Laat dat even bezinken."* · *"Let op wat hier gebeurt."* · *"Lees dat nog eens."* ·
*"En dan nu het echte punt."* Same budget, same fix.

---

## §8 · Dead metaphors, and the logo-swap test

### Dead metaphors

Kill on sight: *a double-edged sword* · *a perfect storm* · *the elephant in the room* ·
*moving the needle* · *drinking the Kool-Aid* · *putting all your eggs in one basket* ·
*boiling the ocean* · *low-hanging fruit*

Generate a fresh one, or take one from [moves.md](moves.md) Move 5 and rewrite the prose
around it.

**One full metaphor per piece**, worked once, then dropped. Two means cut the weaker one.

### The logo-swap test

**The tell:** every brand sounds like every other brand. This is the one that costs money.

> What brand identity are you actually running if you sound like every other vendor in the
> market? If I can swap the logo out and still hit send, there is no voice in there to swap.

**How to run it.** Take the draft. Replace "Conduction" with a competitor's name. Replace our
app names with theirs. Reread.

- If the text still works, **there is no voice in it**. That is the headline finding, and it
  outranks every em-dash you found.
- If the text breaks, because it names a specific thing only we do, a specific number, a
  specific opinion nobody else holds, it passes.

Run it on every piece of product and website copy. Run it on app-store descriptions and
release notes too, which are where generic vendor prose hides most comfortably.

**What makes text survive the swap** (and therefore fail the test): capability lists,
adjective stacks, "we believe" statements, benefit claims any vendor could make. **What
breaks it** (and therefore passes): a named customer, a real number, a scene from the
reader's actual day, an opinion with a cost attached.

---

## §9 · Nobody made a decision

**The tell:** this one explains the other eight.

> Good copy has somebody in it who made a call. This claim over that one. This objection
> first. That proof cut. AI does not decide anything. It takes the average of what everybody
> else already decided and hands it back to you.

### The test

Before the piece ships, answer one question: **what did I decide here?**

Write the answer down for yourself. It should be a sentence naming a specific call:

- *"I led with the procurement clause instead of the sovereignty argument, because the
  audience has heard the sovereignty argument."*
- *"I cut the balanced 'of course open source has downsides' paragraph, because it was there
  to look fair and not because anybody asked."*
- *"I put the objection about migration cost in paragraph two instead of burying it."*

If the honest answer is *"nothing, I covered the topic"*, the piece is the average of
everything already written about it, and it will read that way. Go back and take a position.

### In REVIEW mode

Name the call the writer made. If you cannot find one, say so plainly. **That is the most
expensive finding on the page**, and it belongs above the table, not in it.

### The chief-copy posture

You do not have to stop drafting with AI. Speed is speed. But read every draft the way you
would read a junior's first pass. Kill the flips. Cut the fragments. And before it goes out,
answer the one question.

If the copy is not good, it is not good, and it does not matter how clean it reads or how
fast it came out.

---

## §10 · Final read-through

One last pass, fresh eyes.

1. Anything that sounds generated rather than spoken.
2. Anything polite where it should be sharp.
3. Anything general where it should be specific.
4. Anything an AI would write because the training data is full of it.
5. **Language consistency.** Did Dutch and English get mixed? Pick one. English loan-words
   inside Dutch (*lock-in*, *open source*, *macro*, *cloud*, *stack*) are fine, that is how
   Dutch developers speak. Do not switch register mid-paragraph.
6. **Recycling.** If a persona has a quote catalog, does the draft reuse any of it verbatim?
   Rewrite. See [personas.md](personas.md).

If you spot something and cannot fix it in thirty seconds, cut the sentence.
