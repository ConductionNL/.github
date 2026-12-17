---
name: demo-movie-pipeline
description: "Demo movies of the workspace-demo setups are remade with `./demo movie <name>`: scenes and captions in movies/<name>/, the Fable caption card (variant C, hex + arrow), Conduction opening/closing with sound; traps in prep, closing app name and video size"
metadata:
  node_type: memory
  type: project
  hub: hub_programmes
  originSessionId: 345c9e75-08c3-4dde-9352-2228e55f7e22
  modified: 2026-12-03T22:08:18.697Z
  visibility: public
---

Since 3 Dec 2026 the Playwright demo movies live in ConductionNL/workspace-demo, so every movie can be remade:

- `movies/<name>/`: `movie.js` (scenes only), `captions.<lang>.json`, `movie.json` (setup, actors, app, language), `prep.sh`.
- `movies/lib/record.js` (one window per actor, marks, wait helpers, a click cue per card) and `movies/lib/cut.js` (opening + marks + closing, click under each card, loudness -14 LUFS / -1.5 dBTP, poster).
- `movies/lib/card.js`: the caption card, designed by Fable (#56, round 2 #57). Ruben picked variant C: a pointy-top Conduction-blue hex with the C or an app glyph, a smaller white card ending in a true hex end (cuts parallel to the hex sides), an orange elbow leader ending in an arrow. `show({ name, role })` is the interview lower third.
- `movies/assets/`: opening, closing per app and language, click.wav, rendered once from design-system `preview/films` (render.sh; the design-system commit is in movies/assets/README.md).
- `./demo movie <name> [--lang nl]` resets the demo, records at 1600x900, cuts. Published copies: `docs/movies/` (README Movie column) and identity.conduction.nl/movies (deploy needs Ruben's go).

**Why:** Ruben wanted movies that can be redone and replaced, with a branded card and the generic Conduction intro, outro and sounds (3 Dec 2026). The first KVK movie lived in an untracked `out/` folder.

**How to apply:**
- Set `recordVideo.size`; without it Playwright records 1280x800 whatever the viewport.
- The closing's "Werkt met <app>" is per movie; the first render said "Peilingen" on a Dossiq movie.
- prep scripts use absolute paths: a relative letter path under `set -e` made every upload fail silently.
- Warm Euro-Office off camera after a reset; wait for elements, not fixed seconds (a busy machine broke every fixed wait).
- `php cron.php` beside the container's cron hits a harmless NC34 oc_job_classes race once per new job class.
- Each review round gets a new artifact.
- Ruben's 3 Dec review items for the apps (skeleton layouts, radius token, multiselect chips, tabs with a "Meer..." overflow) went to the cloud lanes via the coordinator.

Related: a private note [[connext-films]] [[each-flow-movie-round-gets-a-new-review-artifact]] [[playwright-recordvideo-starts-at-the-first-painted-frame]]

**4 Dec 2026, published:** KVK, Zuiddrecht and Baarn v1 in workspace-demo docs/movies (#67) and on identity.conduction.nl/movies, section "Demo movies" (design-system #1345: `preview/movies/media/demo-<name>.mp4|png` plus a static card in `preview/movies/index.html`; deployed from ~/ds-film with `node scripts/stage-site.mjs && find _site -size +25M -delete && npx -y wrangler@4 deploy`). Recorded on GitHub runners: the Image workflow takes `movie=<names>` and uploads `movies-<demo>` (C: was full). Launchpad tour: `occ user:setting <user> launchpad pref_walkthroughcompletedversion 3` in prep.

A recorded demo movie belongs in the demo repo as a re-runnable pipeline (reset, prep, record, caption), never as a one-off script in a scratch folder; findings from a recording go back to the building lanes as reopened tasks.
