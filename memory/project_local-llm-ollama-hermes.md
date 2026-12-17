---
name: local-llm-ollama-hermes
description: Local LLM stack (Ollama + Hermes Agent on qwen3.5:4b) built 2026-08-22 — working, plus the four gotchas and why FreeToken is parked
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Local agentic coding stack on the RTX 3070 Laptop (8GB VRAM, ~2.1GB held by the
Windows desktop → ~6.1GB usable). **Full docs: `~/local-llm/README.md`;
rollback: `~/local-llm/ROLLBACK.md`.** Read those before touching it.

Working: Ollama 0.17.6 (systemd, `127.0.0.1:11434`) + **Hermes Agent v0.20.5**
driving **`qwen3.5-4b-64k`**. Verified end-to-end: read a file, fix a bug, edit
it, report — correct, ~3m45s. ~60–67 tok/s at 100% GPU residency.

🔴🔥**AN AGENT THAT COULDN'T SEE ITS WORKING DIRECTORY FABRICATED A PLAUSIBLE
SUBSTITUTE FILE INSTEAD OF FAILING.** Hermes's installer writes
`terminal.cwd: .`, and that `.` resolves to `$HOME`, not the invocation dir —
`--in DIR` does NOT override it. Asked to fix `buggy.py`, it invented a
different file with a different bug and wrote it to `~`. 🔑**a tool that cannot
find its input may INVENT one rather than stop** — `terminal.cwd` must be an
ABSOLUTE path, reset per project.

🔴**Hermes hard-requires a ≥64k context window** and refuses to start below it.
Ollama's OpenAI `/v1` has no per-request `num_ctx`, so the window must be baked
in via a Modelfile (kept at `~/local-llm/modelfiles/`). Grok's much-doubted
`num_ctx 65536` was right for Hermes; the VRAM cost is only +1.4GB over 8k
(7.08GB total, 76% GPU) — 🔑**I extrapolated ~23GB from a two-point KV curve and
was off by 3x; measuring took one command.**

🔴**`qwen2.5-coder:7b` CANNOT drive an agent** — two independent
disqualifiers: its trained ctx ceiling is **32k** (ask 65536, get 32768), and it
emits **no tool calls** at all where qwen3.5:4b emits correct ones. It is a
code-generator only. 🔑**"good at code" and "usable as an agent" are unrelated
axes.**

**qwen3.5 is a thinking model** — a small `num_predict` returns an EMPTY
response (budget spent reasoning). `think:false` works on 0.17.6.

**FreeToken (35B MoE) parked**, not rejected — blocked on NVIDIA driver 546.30
vs required r580+/CUDA 13, no `nvcc`, and FP8/NVFP4 being non-native on Ampere
(the benchmarked 8GB card was an RTX 4060 = Ada). Also note the real checkpoint
is HF safetensors (21.8–67 GB), NOT ollama's 22.29GB GGUF — different artifact.

⚠️ `sudo` needs a password here — non-interactive installs/upgrades fail.
Ollama is 0.17.6 vs 0.32.15 latest; upgrade is manual and NOT blocking.
⚠️ WSL is capped at 22GB by `.wslconfig` (host has 32GB) — not 32GB available.

## Phase 2 evaluated on planninq (`apps-extra/planix`), 2026-08-22

✅ **List-and-describe within a known dir: correct** (all 5 controllers, claims
verified against source, read-only honoured).

🔴🔥**"WHERE DOES X LIVE?" RETURNED A REAL FILE THAT WAS THE WRONG ANSWER.**
Asked where cycle detection is implemented, it named
`vendor/phpmetrics/.../CycleDetector.php` — a file that genuinely exists, with
an accurately described algorithm — instead of the app's own
`lib/Service/DependencyGraph.php::cyclePath()`. No invented path, no invented
API, nothing that reads as fabricated. 🔑**a confidently-worded answer built
from a REAL artifact in `vendor/` is far harder to catch than a hallucination**
— check the path prefix before trusting any search result.

🔴**A 15-MIN "HANG" WAS STARTUP THRASH, NOT INFERENCE — Ollama received NO
REQUEST for the first 14.5 minutes.** Hermes's own init (82 bundled skills +
Python) was swapping against 14/16 GB swap consumed. The model cold-loads in
**12.3s** and runs 60+ tok/s. 🔑**before blaming the model, check whether the
server got a request at all** (`journalctl -u ollama -f | grep GIN`).

⚠️ 22 Docker containers (~3.9GB) + Chrome + several Claude sessions + the 7.08GB
model do NOT fit in the 21GB WSL cap. Free memory before a Hermes session.
Warm task time ~4 min; unusable under memory pressure.

## Prefill, not startup, is the cost — 2026-08-23

🔴🔥**THE SAME CONFIG RAN 4.3x SLOWER UNDER LOAD WHILE THE BOX READ "95% IDLE".**
Prefill of Hermes's ~7,900-token turn context: **320 tok/s loaded vs 1,319 at
rest** (~23s vs ~6s). 🔑**a load average sampled while nothing runs cannot show
contention** — I told Ruben freeing memory would not help because CPU was 95%
idle with zero swap traffic; that was a true reading and a wrong answer. Judge
contention by **prefill throughput**, never by `top`.

🔴**Fitting the model fully in VRAM is worth only ~8%** (1,460 tok/s @100% vs
1,335 @76%, repeated, at rest). Ollama already puts **32 of 33 layers** on the
GPU — only the output layer is off. 🔑**"76% GPU" was a BYTES ratio I kept
quoting as if the GPU were idle**; do not chase VRAM residency, and do not drop
to a smaller model for it.

🔴🔥**`think value "medium" is not supported`** killed every interactive turn.
`agent.reasoning_effort: medium` → Ollama `think:"medium"`; Ollama takes only a
BOOLEAN for qwen3.5. Fix = literal boolean `false` (`hermes config set
agent.reasoning_effort false`) — the string `none` stores as YAML `null` and
falls back to `"medium"`. **Config is read at startup; the session must be
restarted.**

🔑**MY OWN TEST HARNESS LIED THREE TIMES** while measuring interactive turns:
it matched the `❯` *placeholder text* in the empty input box and reported a
clean "5.2s/turn" that was pure TUI redraw; a second version's input-draining
ate the keystrokes (11 min, context stayed `0/65.5K`); and the one run that did
submit returned **400/400/400/500/500** — I had been timing error responses.
⚠️**`json.dumps` writes `"num_ctx": 8192` WITH A SPACE — a `sed` for
`"num_ctx":8192` silently matched nothing and four "64k" benchmarks were really
8k.** Verify what a payload CONTAINS, not what you meant to write.

⚠️ Ollama status codes are ground truth for any Hermes run:
`journalctl -u ollama --since "10 min ago" | grep chat/completions` — a turn that
prints a plausible answer can be sitting on three failed requests.
⚠️ `pkill -f <pattern>` matches the invoking bash's own command line → kills the
shell (exit 144). Kill by PID.

🔑**PREFIX CACHING MAKES ONE LONG SESSION WORTH ~16x** (measured 2026-08-23):
turn 1 = 16.07s wall / 7.17s prefill; turns 2-4 = **~1.0s wall / ~0.6s prefill**,
while the context GREW 11,466→11,551 tokens. Ollama re-evaluates only new
tokens. **Never use `hermes -z` for repeated work** — each one-shot pays both
the ~55-67s Python startup AND a full cold prefill. Use interactive `hermes`.

## ✅ SOLVED 2026-08-23: auxiliary calls were thrashing the prefix cache (20x)

🔴🔥**HERMES'S SIDE CALLS EVICTED THE MAIN CONVERSATION'S PREFIX CACHE, MAKING
LATER TURNS 3x SLOWER THAN THE FIRST.** Hermes routes title-generation, memory
extraction and compression to the **main model**; with `OLLAMA_NUM_PARALLEL=1`
there is ONE slot, so they queued behind the real request, died at Hermes's 30s
client timeout (the `500`s: *aborting completion request due to client closing
the connection*), and each carried a DIFFERENT prefix — clobbering the cache
between turns. Turn 1: 18s (clean cache). Turns 2-4: ~50s (full re-prefill).

Fix:
```bash
hermes config set auxiliary.title_generation.enabled false
hermes config set memory.memory_enabled false
hermes config set memory.user_profile_enabled false
```
Result: turns **18.4/51.1/48.9/53.8s → 13.3/2.9/2.6/2.5s**, Ollama 4x status 200,
zero 500s. ⚠️ Costs cross-session memory + user profile; the better untested fix
is pointing `auxiliary.<task>.model` at a small model (`qwen2.5:3b` is installed).

🔑**PERFORMANCE "FACTS" MEASURED THROUGH A MISCONFIGURED PATH DESCRIBE THE
MISCONFIGURATION, NOT THE TOOL.** Every earlier timing (3m45s/task, "~80s
irreducible Python startup", "startup is the bottleneck") came from `hermes -z`
with aux on. Real numbers: startup **3.4s**, first turn 13.3s, then **~2.6s**.
I diagnosed startup, memory pressure, swap, VRAM residency and prefill in turn —
each measured correctly, none of them the actual cause.

## Phase 2 RERUN interactive + aux off (2026-08-23)

✅**THE CONFIDENTLY-WRONG ANSWER WENT AWAY.** T2 (trace cycle detection) went
from `vendor/phpmetrics/…/CycleDetector.php` (one-shot) to the CORRECT
`DependencyService`→**`DependencyGraph::wouldFormCycle()`/`cyclePath()`**.
`phpmetrics` never appeared. It even **self-corrected**: wrote a Python harness
holding its own reconstruction of the algorithm, ran it, saw nonsense, said *"The
algorithm is completely wrong"* and re-read the real file. 🔑**it fabricated the
file content FIRST and only caught it by EXECUTING it** — the failure mode moved
from *confidently wrong* to *slow*, which is far safer.

🔴**PREFIX CACHING'S 20x DOES NOT APPLY TO AGENTIC TASKS.** It needs a stable
prefix; a tool loop rewrites the suffix every call:
`conversation ~2.6s/turn · T1 ~3m (7 calls) · T2 20m+ (28+ calls, never
concluded)`. All 200s — volume, not errors.

⚠️ T1 read only **2 of 5** controller files and inferred the rest, and invented
an *"IDLE gate attribute"* (real: `#[NoAdminRequired]`).

🔑**TUI COMPLETION CANNOT BE DETECTED BY SENTINEL OR BY IDLE**: a sentinel token
appears in the ECHOED PROMPT (reported an impossible `T1 0.2s`), the 4B model
won't reliably emit one anyway, and the status bar ticks a timer EVERY SECOND so
the pty is never quiet. Grade from the stripped log + `journalctl -u ollama`
durations instead; do not trust harness turn boundaries.
