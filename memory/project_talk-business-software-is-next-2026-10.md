---
name: talk-business-software-is-next-2026-10
description: "Ruben's 28 Oct 2026 talk \"Business software is next\" (angry citizens, trust + store), its public cn-deck on identity.conduction.nl/decks, and the abstract facts that were wrong"
metadata:
  node_type: memory
  type: project
  hub: hub_business
  originSessionId: 2d3e1a2d-01b8-40c0-bd52-c609edb8cbd1
  modified: 2026-10-27T20:26:44.105Z
  visibility: public
---

Talk 2026-10-28, 30 min + 3-min Buildiq demo, English. Deck: design-system `preview/decks/business-software-next.html` (PR #681, merged + deployed 27 Oct), live at identity.conduction.nl/decks/business-software-next (`?notes` shows speaker notes; cn-deck gained `<aside class="cn-notes">` in that PR). PDFs in Ruben's Downloads.

Spine Ruben set: "We have thousands of angry citizens, the only thing we need to do is empower them." Empowerment needs (1) trust and security: a framework for the basics + apps as configuration so AI builds safely; (2) a platform/store: organisations find apps, developers get paid. Opens with "who here writes code? how was your last week?" + WordPress's weekly CVE count (Wordfence weekly reports). Joke: Microsoft's 26 Oct 2026 voluntary buyout offer to ~60,000 (~27-30%) staff, which are buyouts, NOT layoffs.

The abstract (and the May blog [[nextcloud-platform-not-suite-positioning]]) had wrong facts, corrected in the deck:
- WordPress is 39.6% (W3Techs Oct 2026), 43.6% was the Jan 2025 peak; it is declining.
- Power Platform 500M is Lamanna's ambition with no year; "by 2030" is unsourced.
- The CLOUD Act does not "block" EU governments legally; it is a legal risk (Microsoft France under oath, June 2025).
- "Nextcloud has 16 million users" has no public source; use 2M+ new users in 2025 and the French Ministry of Education 400k → 1.2M.
- Ideas are not copyrightable, so "IP to contributors" needs a contract stake; Ruben chose to keep the abstract's wording on the slide.

From 28 Oct the source of truth is Ruben's own PowerPoint `Downloads\business-software-next.pptx` (rebuilt from the template slides of OpenBuild.pptx, then edited by Ruben). Never overwrite it with a regenerated file; the HTML deck and PR #691 may lag behind it.

**Why:** the blog and abstract will be reused; these numbers will resurface.
**How to apply:** reuse the corrected figures, not the blog's, in any later talk or post. Related: [[deck-component-library-2026-06-14]], a private note (its pitch figures stay private).

## The film (29 Oct to 1 Nov 2026)
design-system branch `feat/film-business-software-next`: storyboard `preview/films/business-software-next/boards/talk/` (44 stills, one shared kit.js), film.js + animate.js. Ruben's director notes so far:
- Speak to ONE viewer, never a room ("Do you write code?", not "Who here writes code?").
- 1.5 s of silence between "How was your week?" and "Mine sucked."
- 🔴 Dropped voice versions (30 Oct): render only `--voice off`; pace scenes by reading time, not by takes. The voice takes stay committed but unused.
- 🔴 It must feel like ONE continuous movie, not a collection of screens. A storyboard wall with visible card edges failed ("too much the same, I see screens"); so did hard cuts between slide-like scenes.
- Chapter slides are presentation furniture; in a film the chapter lives inside the motion.
Renders land in ~/memcap-work/bsn-film and Ruben's Downloads; renders write ~1.7 GB of PNG frames, check `df -h /` first.

- 2026-11-09 harvest (session 2d3e1a2d, film state to ~3 Nov): after the failed wall cut, Ruben approved the "one movie" concept on a 75 s test: the word "you" in "Do you write code?" folds into the orange hex, which is the hero for the whole film and BUILDS every screen (starts counters, drops strips, presses buttons) from a logical resting place (full stop, marker, bullet, timeline step, ∞). His standing note: the hex must always have a logical place to stick. Final cut delivered: `Downloads\business-software-next-onemovie.mp4` (6:00, no voice, 159 MB), after build, an independent review (verdict "a slide deck with a hex courier": 16 identical hex wipes, white flashes, chapter screens) and a fix round (3 wipes max, carries between scenes, one cobalt world, chapters as labels on the first screen of a row). Open notes at hand-off: login-dialog carry balloons white, strip text small, short hex-only moments after pull-outs, hex does not yet drag cells, music not composed. The rules went into the brand-film skill section "One movie, not a collection of screens" (design-system PR #828, unmerged at hand-off). Other facts: the site's NL/EN switch was visible in every film capture since 17 Oct until `lang.js` hid it during capture; these renders (86-171 MB) exceed the 25 MiB /movies limit, so a lighter web export is needed before publishing; xkcd strips (CC BY-NC) and Ruben's screen recording cannot go into a film (UI is always redrawn from boards); a render running as a `systemd-run --user` unit vanished once when the user systemd manager restarted, so check the unit still exists and restart it under a new name. Slide 12 "The open workspace" has five blocks (Nextcloud, Office, OpenProject, XWiki, Matrix) and slide 13 splits office software (year one, nearly solved in the open) from business software (year three, the long tail this talk is about).
