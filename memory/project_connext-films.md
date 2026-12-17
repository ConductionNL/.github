---
name: connext-films
description: "ConNext brand film + per-app films (Pipelinq, Learniq first), built in code in design-system preview/films; state, decisions, where everything lives (started 2026-09-27)"
metadata:
  node_type: memory
  type: project
  originSessionId: d952d9bc-5771-4d93-948b-14b3d5bd1f78
  modified: 2026-09-27T16:30:50.952Z
  hub: hub_programmes
  visibility: public
---

Code-built motion films for Conduction, started 2026-09-27 from Ruben's "showreel" request.
Engine, tools and the `brand-film` skill live in **ConductionNL/design-system** (pushed to
`main` at f0d80a2 with Ruben's explicit approval: the auto-mode classifier blocks a push to
design-system main as a "Production Deploy" until he says so).

**Where things are**
- Private clone: `~/memcap-work/ds-connext-film` (branch feat/connext-film-and-app-glyphs).
- Engine `preview/films/_lib/`, harness `preview/films/board.html?film=<slug>&v=<variant>`,
  tools `scripts/films/` (film.mjs render/stills/sheet/cues, score.mjs, storyboard.mjs),
  skill `.claude/skills/brand-film/SKILL.md`, ledger `preview/films/connext/sources.json`.
- Review dir (NOT in the repo, survives WSL restarts): `~/memcap-work/ds-connext-film-review/`
  with `bible.md` (binding rules, revised for 16:9), research JSON, stills, storyboard pages.

**Decisions (Ruben 2026-09-27)**: ConNext film = direction A "one take"; app films = C
"proof" on the app template (one general slot each: Pipelinq data layer, Learniq
notification); all films **16:9 1920x1080**; **no terracotta**; **orange text, never text in
an orange box**; "Nextcloud" white; Portaliq store icon; ConNext film adds a notification
and an assistant beat. Storyboards approved before the 16:9 switch.

**Round 3 (same day, 16:9 storyboard `3ssSYn2woDGS2xZDpaEyTL`)**: ConNext A16 approved; films run
**18.75 s = 10 bars at 24 fps (450 frames)**; install call = one orange line; notification beat keeps
the Nextcloud-blue frame; assistant beat adds "It asks first."; Lucide bell (`#icon-bell`); Learniq
lines shortened. Order: animate ConNext first, then the app films (their 16:9 v2 boards await
approval). Pushed to design-system main at 7e097b2 (23:40).

**Round 4 (after watching the animated film `1J2gfFrwpJCbcunkiZfvM7`)**: films become MODULAR:
shared Conduction opening (ripple to a hex of all app icons, ripple turns them away, company name;
electricity sound) + body + shared "Built on ConNext" closing (data layer on Nextcloud and its real
connections) + shared install board (+ "100% open source. Free to use. Pay for an SLA when your
company grows."). ConNext body adds a flows board and a reworked assistant board (apps give the
assistant data AND actions; it always asks permission). App films show the app's own name, not the
ConNext mark (done in _lib/ui.js appMark). Pipelinq 16:9 storyboard approved; Learniq not yet.
Master MP4 into brand/assets/films/ once final.

**Round 5 (notes on round-4 page `QJSkHxNLnSc1BivaA2SAdw`, 09-28)**: no bell sound anywhere, use a
click; Buildiq out of all films (moving to Nextcloud), opening heart = OpenRegister; s1 = lead record
+ line diagram to Nextcloud apps in Nextcloud blue; bell scene in app-window design; Built-on without
green or blue tiles (his note breaks off at "we should also": ask); install board = "Install the app.
Use the app. Own your data." + "Always 100% open source and free to use." (no SLA); ~45 words. Round 4
pushed to main at 1e4c697. Per-scene notes live in the storyboard page's db `notes` collection.

**Round 6 (notes on round-5 film page `15CySdWkq9rEp5MTXArPpi`)**: no full stops on screen anywhere;
Nextcloud's own apps may be Nextcloud blue (names as text in cyan #1CAFFF for contrast); install board
= Conduction avatar + Conduction wordmark, bigger open-source line; lead scene = hex grid, components
load one by one with "Manage from Deck"-style lines; notifications = say what (instant, desktop +
mobile) and show a phone push + desktop toast; assistant = say what it does (ask the Nextcloud
Assistant, it prepares actions and suggestions); opening ends on a DRY click (score.mjs dry: true).
Round 5 film + opening fixes committed locally (5d8356f, cec3869), not yet pushed.

**FINAL (09-28)**: the ConNext film (round 6, 41.25 s, 72 words) is approved and pushed to main at
75f4f80 with its master at brand/assets/films/connext-film-1080p.mp4; review page `H3fJN6zzM7EqDhMiqePFDF`,
opening page `EVFFAxmUVopZCaEqCTe7iC`. Next: Pipelinq app film (animating), then Learniq (not approved).

**Storyboard artifacts** (account-bound, the page dirs are the record): three directions
`1WSvitSmedqWQoCh2NiK7e`; three films `S1k6GmTVncCgKrQaLWroHr`.

**Truth sources**: app films show only stable-release features (Pipelinq 0.5.1, Learniq
0.3.0); "enter a client once and every app updates" is NOT shipped; no app counts on screen.

**Why:** a film program Ruben wants per product; each film reuses the template.
**How to apply:** resume from the review dir's PROGRESS.md files; brief every agent to save
progress per step (four agents died on rate limits in one day); follow [[design-system-push-to-main]]
only after asking, because the classifier now gates it.

- 2026-09-28 Round 8 (Ruben): never claim "no seat fee" / flat cost as you grow (Nextcloud SLA price grows with the org); no AI in government casework films (use the flow builder); weak USPs: "ID lookups logged", "callback skips holidays". Strong: Pipelinq KCC call pop-up → citizen 360 dashboard + xWiki knowledge while typing; Dossiq document editing in the case, case-type sharing via store. Full list in ~/memcap-work/ds-connext-film-review/bible.md.
- 2026-09-28 audience storyboards page (9 films) now at https://claude.ai/artifact/2D8P7eWpxgqTq1aBD6WX5A (republished after account switch; old VeHteb1wgXjFJjKJvqBd4b gone). Page dir ~/memcap-work/ds-connext-film-review/storyboard-audiences.
- 2026-09-28 artifacts (account 2): archiving storyboard QVebkGuHurDpg9ojudXfGK · Thematiq/Keepiq 9Au3fc1qVPJjBPJsbKFAiq · L1 (OR/integriq/filinq/stackiq) M9zVV2ggpovBUDC2wFBSnE · L2 (decidiq/hermiq/humaniq/shillinq) UswoY6DUUdQQzdDDVkkikP · FILMS: Dossiq casework Bczpz3L5HewvkJPqVwa4gJ, archiving MkRL8sEr9N15khJhj1gs3G (mp4 >15MB → asset store). Clones: ds-connext-film (725e948), ds-archiving-film (c5861c3), ds-tk-film, ds-l1/l2/l3-film; nothing pushed. L3 lane running (opencatalogi, launchpad, larpinq, versioniq, planninq).
- 2026-09-28 ALL-storyboards page https://claude.ai/artifact/PegeGN2qXN62gjE3scsaFi (storyboard-all/, rebuilt by build-all.py from every storyboard-* dir; republish after each lane).
- 2026-09-28 END OF SESSION STATE: 34 films storyboarded, rounds 7-18 applied (promise first, no "free", Built on Nextcloud, round 18 copy pass). Review page PegeGN2qXN62gjE3scsaFi (build-all.py --mark after each publish). Rendered: Dossiq casework (Bczpz3L5HewvkJPqVwa4gJ, 41 s, round 18), archiving (MkRL8sEr9N15khJhj1gs3G, round 16 "Je werkplek is het archief" rendered, no e-Depot, no gratis), ConNext re-rendered w/o "free" (clone only, no page). Clones (nothing pushed): ds-connext-film, ds-archiving-film, ds-tk-film, ds-l1/l2/l3-film; each carries its own _lib copy, so an integration merge is needed before pushing. Rules in ~/memcap-work/ds-connext-film-review/bible.md.
- 2026-09-28 rounds 19-21 done on storyboards: promise = "What if ...?" question (no answer card), Keepiq and Thematiq merged to one film each, Dossiq pitched as decision-making tool, new shared closing (connection scene + Install it/Use it/Own it, closing.js from ds-connext-film aa33d0f copied into every clone; legacy:true keeps old masters). 32 films. Both rendered films (Dossiq, archiving) still show older copy; re-render only on Ruben's word.
- 2026-09-28 ACCOUNT SWITCH PREP: ~/memcap-work/ds-connext-film-review/REPUBLISH.md lists every page dir, capability and asset step to rebuild the artifacts on a new account.
- 2026-09-28 account 3 links: all storyboards NAB3X92mYkNCUVzVmjaVux · Dossiq film Xmf4HQYHqi5SEPbYbvdRpB · archiving film E1Pzrw7csr7wHVU5UnReVX · concepts QqiGyzWVUJD2mfYnStDDwQ (old links dead).
- 2026-09-28 FILMS rendered (account 3): Thematiq FxQQ38JVGKZ6jG7axGvrcZ · Keepiq J7Rv9vaGzmXgRoWZNtPMmD (masters 28-31 MB in film-*/; *-web.mp4 3.6 Mbps two-pass copies uploaded as assets, asset cap 20 MiB).
- 2026-09-28 transitions + new Built on review page Dprws44R7pzvvUJq9XbUmQ; Dossiq film re-rendered (rounds 21-27, 45 s) on Xmf4HQYHqi5SEPbYbvdRpB. Shared lib head ff71140 (R27-PORT.md); tk/archiving renders + l1/l2/l3 ports running.
- 2026-09-28 rounds 26-27d DONE: all 4 films re-rendered on account-3 pages (Thematiq, Keepiq, Dossiq, archiving); shared lib head a49162f; combined page NAB3X92mYkNCUVzVmjaVux current.
- 2026-09-29 rounds 27e-28f DONE: current line retired, one solid grid, full field + white ring, opening lockup on clear ground; Thematiq (ownership is a style), Keepiq (key story, 41 s), archiving (answer card + Integriq, 45 s), Dossiq all re-rendered on their account-3 pages; combined page current. Shared lib head d6a3290.
- 2026-09-29 rounds 28g-28i DONE: lines draw off as white ring flips in; Thematiq style variables (179 vars / 33 components, real components restyle); Keepiq titles Get/Share passwords and certificates. All 4 films re-rendered on their account-3 pages; combined page current. Shared lib head 49babd5.
- 2026-09-29 rounds 28j-28k DONE: quicker C + 'Works with <app>' rolling name (names on 5 of 9 cells, Ruben's call); Keepiq 'Use' slide (browser autofill, phone one-tap copy), 45 s. All 4 films re-rendered on account-3 pages; combined page current. Shared lib head 313b218.
- 2026-09-29 round 28l DONE: used screens fade after their scene (Thematiq, Keepiq fixed + re-rendered; Dossiq and archiving audited clean).

- 2026-10-19 harvest (session d952d9bc, ran to ~10-09): 🔴 **The rules file moved.** `~/memcap-work/ds-connext-film-review/` (bible, renders, stills, page scripts) was deleted by another session's disk cleanup around 10-06. The bible was rebuilt from transcripts and now lives in the repo: **design-system `preview/films/BIBLE.md`** on `main`. It is the source of truth for every round decision, including Ruben's product-messaging rulings that also apply outside films: no "seat fee"/flat-cost claim; no "free/gratis" (say "100% open source"); "Built on Nextcloud", not ConNext; Dossiq pitched as a decision-making tool, no AI in government casework; Keepiq says "passwords"; Thematiq says "style variables", never "tokens" (179 = 123 component + 56 brand variables over 33 components, from thematiq `scripts/mapping/component-tokens.json`; the docs' 53 is stale); archiving pitch = the Nextcloud workspace IS the DMS and archive, no separate archive, e-Depot is not a selling point; local acronyms (BSN, DigiD, ZGW, BIO, WBSO) go in a small picture label, never in an English caption; release films may claim spec'd/unbuilt features.
- Final state: the six film clones were merged as design-system PR #95 (with #96 film skill + #97 CodeQL fix) into `main` at eab52a7f on 2026-10-0x; PR #102 (archiefwaardig DMS film, first voiced film in Ruben's trained voice, rounds 30-31) squash-merged as 0d0c656 and deployed: **https://identity.conduction.nl/movies/** (27 films, 44 storyboard directions, film-kit zip). New skill: `.claude/skills/film/` (motion tokens, timeline, kinetic-type, grid-check.mjs, review loop). Round 30: the Conduction opening and the attached closing (Built on, install board) are never voiced. Round 31: render four variants (NL/EN x with/without voice) via `scripts/films/variants.mjs`; ground app claims in `scripts/films/app-facts.mjs <app>` (digest of /capabilities and /screens JSON). Film pages are silent in the browser unless `scripts/films/browser-mix.mjs` writes a `mix.mp3` next to each page (PR #142, merged; its deploy was still pending Ruben's per-deploy go).
- Portaliq is ONE film now (round 29-29c, 60 s): audience = functional admins of municipalities and housing corporations; "clients (or citizens)" / "tickets (cases)" on first mention, then "clients"/"tickets"; client-facing portal pages drawn standalone (no Nextcloud chrome), only the page builder and Tables inside Nextcloud; admin "You design the portal" then a client login scene.
- Archiefwaardig DMS film (PR #102) reuses the public XENA demo (github.com/EHa-1999/XENA, Erik Hoekstra, Gemeente Haarlem, EUPL-1.2): Ruben chose no Haarlem mention on screen; attribution sits only in `film.js` header and BRIEF.md.
- claude.ai artifacts cannot offer a file download; to hand Ruben a video, copy it to `/mnt/c/Users/ruben/Downloads/`. A page embedding video as a data URI must stay under 16 MB.
- 2026-10-26: design-system #591 rewrote the brand-film skill (modular film, directions on /movies, motion-token director notes; voice repo = voice-lab) and #593 re-rendered Thematiq, Keepiq, Dossiq casework (EN) and archiving (NL), no voice: /movies now has 8 videos; both deployed with `wrangler deploy` (Ruben approved). Renders + contact sheets in ~/memcap-work/film-renders-2026-10-26/. 🔴 The install line is "The code stays open source, the data stays yours" (round 22, confirmed as round 32); the closing.js header comment said "your data" and fooled me into asking Ruben the wrong question: read the string (`INSTALL.line`), not the comment. `variants.mjs` now skips a language a film lacks (no `film.langs` = its `<html lang>`) and a voiced cut of an unvoiced film (#596, deployed). The bible's opening sections carry *Superseded* notes naming the replacing round; read rounds, not the opening.
