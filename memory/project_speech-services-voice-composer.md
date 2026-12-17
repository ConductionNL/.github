---
name: speech-services-voice-composer
description: "Speech in the AI composer: browser engine = vendor cloud, hermiq's local whisper, per-agent voice* policy — shipped in nc-vue 2.9.0 (2026-08-20)"
metadata:
  node_type: memory
  type: project
  originSessionId: 714b42bd-1355-4852-af2e-c00fbec60270
  modified: 2026-08-20T21:09:53.646Z
  hub: hub_programmes
  visibility: public
---

## The fact that reframes every speech decision

🔴 **THE BROWSER SPEECH ENGINE IS A CLOUD ENGINE.** `SpeechRecognition` /
`webkitSpeechRecognition` streams the microphone to **Google** in Chrome and to
Apple in Safari; Firefox has none at all. "Browser" reads as "on device" and is
not. Any UI offering the choice must label it by **where the audio goes**, not by
API name — a municipal CISO cannot be expected to know this.

## What shipped 2026-08-20 (nc-vue 2.9.0, hermiq PR #439)

- **The mic icon was inverted**: `MicrophoneOff` (the muted glyph) rendered
  *while recording*. Fixed: filled `Microphone` live, `MicrophoneOutline` idle.
  Dictation had **zero test coverage**, so an inverted icon was as green as a
  correct one.
- **Silence**: releases the mic and does nothing else — the transcript stays
  unsent. Armed by the first RESULT, not by `start()` (else it closes on someone
  who paused to think). Auto-send belongs only to conversation mode.
- **Per-agent policy** on the Agent schema (v0.6.0, register v0.29.0):
  `voiceInputEngine` / `voiceOutputEngine` (`auto|browser|local|off`),
  `voiceSilenceTimeout`, `voiceConversationEnabled`.
  ⚠️ **`voice*`, NOT `talk*`** — `talkEnabled` already exists and means Nextcloud
  Talk ROOMS, not microphones.
- 🔴 **`local` never falls back to `browser`**, even when the local service is
  down. A fallback that quietly reaches a cloud service for an agent chosen
  because its subject matter must not is the incident, not a degradation.
- **Two controls**: microphone dictates, headset converses. In conversation mode
  the mic reopens only when the PANEL says so, after the reply finished being
  SPOKEN — reopening on stream-end records the agent through the speakers and
  sends it back as the user's next turn, on a loop.

## Local speech performance (measured, CPU-only Ryzen 7 5800H, 4.6s clip, warm)

| model | latency |
|---|---|
| `large-v3-turbo` (the DEFAULT) | **81s** |
| `large-v3-turbo` + int8 | 55s |
| `Systran/faster-whisper-small` + int8 | 17–23s |
| `Systran/faster-whisper-base` + int8 | **3.1s** |

🔑 **The shipped default is a GPU model.** CPU deployments must set
`occ config:app:set hermiq speech_stt_model --value="Systran/faster-whisper-base"`.
`WHISPER__COMPUTE_TYPE=int8` is worth 1.5× (without it CTranslate2 runs the
float16 conversion, emulated on CPU). `WHISPER__CPU_THREADS` is worth **nothing**
measurable — 8 threads gave 17.5s and 23.0s against 19.4s at the default.
Kokoro TTS ≈ 3.4× realtime, so local synthesis is a fallback, not a default.

⚠️ **Latency numbers from synthesised probe audio say NOTHING about accuracy** —
my probe was an English Kokoro voice reading Dutch, so every transcript was
mangled by the input, not the model.

## Composer ↔ backend

The composer calls hermiq's own `POST /api/speech/transcriptions` (synchronous,
2.8s warm) rather than `core:audio2text`, which takes a **file id** and would
write every dictated sentence into the user's Files and poll for it. The
TaskProcessing providers stay for Assistant/Talk; both paths meet at
`SpeechClient`. `GET /api/speech/capabilities` REACHES the sidecar —
see [[registered-is-not-reachable]].

## Index detail moved out of MEMORY.md (2026-08-20)

- **THE BROWSER SPEECH ENGINE IS A CLOUD ENGINE — Chrome streams the mic to GOOGLE.**
  "Browser" reads as "on device" and is not. **Label engines by WHERE THE AUDIO GOES.**
  Per-agent policy keys are `voice*`, NOT `talk*` — `talk*` means Talk ROOMS.
  **`local` NEVER falls back to `browser`.**
- **REGISTERED IS NOT REACHABLE** → [[registered-is-not-reachable]]: NC advertised
  `core:audio2text` for months with the sidecar unreachable. The tell was **ZERO tasks
  ever scheduled**. ⚠️ A published docker port is SILENTLY INERT on an
  `internal: true` network.
- **A `data()` THAT READS A COMPUTED KILLS THE HOST PAGE** → [[a-vue-data-that-reads-a-computed-kills-the-page]]
  — and e2e blames the PAGE, never the component that threw. Unit tests never mounted
  it; only e2e ran it.
- ⚠️ whisper `large-v3-turbo` is a **GPU** model: 81s for a 4.6s clip on CPU vs 3.1s
  for `faster-whisper-base`+int8. **Latency from synthesised probe audio says NOTHING
  about accuracy.**
