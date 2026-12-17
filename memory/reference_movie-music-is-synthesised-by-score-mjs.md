---
name: movie-music-is-synthesised-by-score-mjs
description: "There is no 'background music skill': all film sound is synthesised in code by design-system scripts/films/score.mjs (a 128 BPM bed plus cues, -14 LUFS). Demo movie bodies were 'clicks over silence' until a movie.json music option (7 Dec 2026, op-connect first)."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---

**How film sound works** (checked 7 Dec 2026):
- design-system `scripts/films/score.mjs` turns a cue list into a mixed WAV, loudness-normalised to `--lufs -14 --tp -1.5`. The cue list comes from `film.mjs cues`: `{duration, bpm, cues:[{t,kind,...}], music:{bars, chords[[midi]], bass[midi], parts:{kick,hat,clap,bass,pad:[[from,to)]}, loop}}`.
- The synths live in `scripts/films/lib/synth.mjs`.
- The film bible (`preview/films/BIBLE.md`, Sound) sets the rules: synthesised only, no licensed music; a 128 BPM bed; a gentle first 3 s; no bell (a dry click instead); the bed ducks 15 dB under a voice-over.

**Where it was used:**
- Product films, and the shared opening and closings, rendered into workspace-demo `movies/assets/` by `render.sh`.
- Demo movie BODIES had no music: workspace-demo `movies/lib/cut.js` lays "the clicks over silence" between the opening and the closing.

**Change (Ruben, 7 Dec 2026):** a reusable optional `music` block in `movie.json`, read by cut.js and rendered with score.mjs. Ruben chose a calm character (pad and soft bass, no drums, in the Connect intro's key and tempo). It is switched on for op-connect only; without it, every cut stays byte-identical. Built by lane CB, round 3.

**How to apply:** when someone asks for "the music skill", point here. New music is a `music` declaration plus score.mjs, never an audio file. Related: [[nextcloud-openproject-connect-film]]

**Outcome (Ruben, 8 Dec 2026):** the bed was tried on op-connect and REMOVED: "it is not making the movie better". The option stays in cut.js (workspace-demo #253), but no demo movie uses it. Don't propose a music bed for demo movies again unless Ruben asks.
