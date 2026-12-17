---
name: absence-in-the-place-i-looked-is-not-absence
description: "Three wrong root causes in one session, same shape: I looked in ONE plausible place, found nothing, and reported the thing as missing. It existed elsewhere every time — and twice the evidence was already in front of me."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-02T17:48:09.041Z
  hub: hub_ci-probe-design
  visibility: public
---

🔴🔥 **"I did not find it where I looked" is not "it does not exist."** Three
times on 2026-09-02 I filed or asserted a confident root cause that was wrong in
exactly this way, twice publicly on other teams' repos.

| I claimed | I looked in | It actually lived in |
|---|---|---|
| dossiq's `WorkGroup` is undefined | `menu-layout.json` (`groups` key) | `manifest.json`'s `menu` array |
| OpenRegister emits no rejection event | `TaskSequenceService::close()` | `TaskService` → `TaskTerminalEvent` |
| learniq's 23 routes are deleted | a failing e2e run | all live; the BASE was wrong |

🔑 **The cost is not the wrong belief, it is what you build on it.** The dossiq
one produced two long, confident issue comments and nearly a fix to a file that
was correct. The OpenRegister one produced an upstream issue asking a team to
build something that already existed — and I had approval to implement it.

## Two specific traps

⚠️ **The answer was IN the output I was already reading, twice.**
- dossiq's helper printed `Available navigating labels: [... "All issues",
  "Assigned to me" ...]`. Those ARE the renamed entries. I read "Cases and My
  work are absent" and stopped, instead of asking what the unfamiliar names were.
- `TaskSequenceCompletedEvent`'s docblock states the full four-event replacement
  mapping, including "one completing with a rejecting outcome replaces
  Rejected". I read the file and missed the sentence answering my question.

⚠️ **Symmetry is a hypothesis, not a finding.** Approve dispatched from
`advance()`, so I expected reject to dispatch from `close()`, found nothing, and
concluded the signal was missing. The design put it one level down, on the task.
When a symmetric counterpart is absent, look at the OTHER levels before
concluding it does not exist.

🔑 **Before filing a "missing X" against another team, spend one grep on the
whole repo, not the file you expect:**

```bash
git grep -n "X" -- lib/            # not just the class you were reading
grep -rn "dispatchTyped\|new .*Event" lib/Service/ | grep -i <domain>
```

🔑 **A renamed thing looks exactly like a deleted thing.** Both present as "not
found under the name I know". Distinguish them by looking at what IS there and
asking whether it is the same entity — [[a-renamed-app-id-silently-hid-the-buildiq-button]]
is the same shape, and so is
[[moving-off-hash-routing-silently-hollows-the-e2e-suite]]'s route list.

🔑 **Correct it where you asserted it.** All three were withdrawn on the issue or
PR carrying the claim, saying plainly what was wrong and why, because a confident
wrong diagnosis left standing is worse than none — someone will act on it.

See also [[i-measured-the-wrong-version-three-times]] and
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
