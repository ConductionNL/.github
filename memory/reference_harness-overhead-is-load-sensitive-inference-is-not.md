---
name: harness-overhead-is-load-sensitive-inference-is-not
description: "The Claude CLI's duration_api_ms was being DISCARDED by hermiq's runner; capturing it showed inference is ~constant (~2.1-2.7s) while local process start + session init swings 7x with machine load — so a slow agent turn is almost never the model"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-17T07:42:26.156Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

🔴🔥🔥 **THE SLOW PART OF AN AGENT TURN IS THE HARNESS, AND IT IS THE ONLY PART
THAT DEGRADES UNDER LOAD.**

Measured on hermiq's llm-runner, 2026-08-17, same trivial prompt ("reply OK")
throughout:

| machine load | CLI spawn→close | API time | non-API overhead |
|---|---|---|---|
| ~9–14 | 3.4–4.8s | 2.15–2.55s | **1.3–2.3s** |
| ~28 | 5.8–11.9s | 2.65–2.72s | **3.1–9.2s** |

**Inference varied 27%. Local overhead varied 7×.** A 22s user-visible turn was
~2.7s of model and ~9s of process startup. Adding CPU pressure does not slow the
model — it slows *starting the thing that calls* the model.

## The instrument that made it visible

🔑 **The CLI reports its own split and hermiq was THROWING IT AWAY.**
`claude -p --output-format json` emits `duration_ms` and `duration_api_ms`;
`parseClaudeJson()` returned only `{text, toolCalls, usage}` and dropped both. So
every measurement from outside attributed ALL of it to inference — which is
exactly the wrong conclusion, and the one I held for most of a session.

⚠️ **`duration_api_ms` can EXCEED `duration_ms`** — so `duration_ms - duration_api_ms`
is NOT the overhead and goes negative. The trustworthy pair is **your own
spawn→close wall vs `duration_api_ms`**. Measure the wall yourself; take only the
API number from the CLI.

## Two instrument traps hit on the way

🔴 **BASIC AUTH INFLATED EVERY NUMBER BY ~1–2s** (bcrypt per request). It made a
normal Nextcloud app request look like 1.0–3.1s when a real session cookie does
the same work in ~240ms. See [[basic-auth-curl-inflates-every-timing]].

🔴 **MY COOKIE LOGIN FAILED AND EVERY "FAST" NUMBER WAS A 401.** curl reported
0.13–0.40s vs Basic's 1.0–1.8s and I nearly filed that as the speedup — the
cookie responses were **43 bytes of `{"message":"Current user is not logged in"}`**
while the authenticated ones were **26,768 bytes**. Checking only the time, or
only "non-empty", accepts it. **Assert the status AND a plausible byte count
before comparing two timings.** Fix that worked: measure from an already
authenticated browser session via `fetch` + `performance.now()`.

## Nextcloud is not the problem (the ladder, real session, warm)

| request | warm |
|---|---|
| `status.php` (no app boot) | ~100ms |
| core `capabilities` | ~250–370ms |
| hermiq `agents` (app boot + OpenRegister query) | **~240ms** |

🔑 hermiq's app bootstrap is **at core baseline** — the suspected "1/3 second per
request of hermiq bootstrap" is just what a Nextcloud request costs. Don't chase
it.

⚠️ Measuring from a page that is itself heavy (the ONLYOFFICE editor page) adds
its own CPU contention to the numbers. Measure from a light page.

## The lever this implies

Process start + session init is paid **fresh every turn** and is CPU-bound, so a
persistent/pooled CLI process removes the component that both costs the most and
degrades worst — far more valuable than the ~0.2–0.46s MCP preflight HEAD (a full
Nextcloud bootstrap run serially before every governed spawn, and cacheable).

See [[measure-the-entrypoint-not-the-chunk]],
[[local-e2e-failures-were-my-own-throttle]].
