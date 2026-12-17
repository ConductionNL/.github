---
name: my-briefs-amplify-agents-narrow
description: As coordinator I relay findings at higher confidence than their evidence supports; six agents had to narrow my claims in one session
metadata:
  node_type: memory
  type: feedback
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T20:59:53.401Z
  hub: hub_agent-orchestration
  visibility: public
---

**When I coordinate agents, I relay findings at a higher confidence than the
evidence supports — and the correction always comes from the agent, never from me.**

2026-08-11, one session, six times:

| I relayed as established | What it actually was |
|---|---|
| *"OpenRegister's REST API never dispatches the pre-write event — every OR guard in the fleet is inert"* | **`SaveObjects.php` (bulk) vs `SaveObject.php` (REST)** — one character. The REST path dispatches; a veto returns **422**. Real defect: the bulk endpoint only. |
| *"OR does not enforce per-object authz"* | True only **intra-organisation** — multitenancy filtering is on by default and per-object `private` still clamps. |
| *"the bulk endpoint is unguarded"* | `_rbac`, `_multitenancy`, `validation` are all **true**; only `events: false`. Not an RBAC hole. |
| *"a moving `additional-apps` ref caused the failure on three branches"* | The observation licenses **"not caused by this diff"** only. The mechanism was never controlled; its own author withdrew it. |
| *"`#349` moves the verdict in at least two repos"* | **Exactly one** — decidesk. |
| *"a green gate-19 cell is never evidence"* → then *"a remediation PR always enters scope"* | **Both too broad.** Stable form: **say which artefact you changed.** |

**Why:** a finding arrives with its discoverer's caveats attached, and I strip them
when compressing it into the next brief. The compression is the point of
coordinating — but **confidence is not the part to compress.**

**How to apply:**
- **Carry the caveat into the brief, or carry nothing.** *"Confirmed by X; the
  mechanism was not controlled"* is one extra clause and it is the whole difference.
- **Name the file AND confirm it is the path the caller takes.** The
  `SaveObjects`/`SaveObject` miss was a grep landing one character away and
  producing a confident, fully-evidenced, wrong conclusion.
- **Expect agents to narrow, and say so in the brief** — *"if this claim is
  narrower than I have stated, narrow it and tell me."* The openregister agent's
  framing is the standard: *"I narrowed the brief rather than repeating it… the
  honest claim is the one that survives someone checking it."*
- 🔑 **An amplified claim is worse than a vague one**, because it licenses action.
  Two agents were within one command of acting on mine — one about to cancel a
  healthy CI job, one about to treat a live app feature as platform-broken.

See [[my-own-measurements-outran-their-evidence]] — same failure, solo
rather than coordinating. The escalation from one agent's transcript into ten
briefs is what makes it costlier here.

## 🔴 The same day, the mirror image: I ENFORCED A RULE ON AGENTS AND EXEMPTED MY OWN REPORTING

I made *"quote the `COVERAGE: N of 64` line beside any green"* a standing instruction
in every brief — because a green over 25 gates and a green over 61 print almost the
same word. Then I reported **"green went 2 → 6"** to Ruben **twice**, from CI's
`success` flag, without reading the coverage line myself.

Measured afterwards:

| app | CI | COVERAGE | reality |
|---|---|---|---|
| portaliq | ✅ | **58 of 64** | genuinely green |
| zaakafhandelapp | ✅ | **54 of 64** | genuinely green |
| opencatalogi | ✅ | 34 of 64 | gate-19 = **31** |
| procest | ✅ | 34 of 64 | gate-19 = **1161** |
| doriath | ✅ | 34 of 64 | gate-19 = **149** |
| docudesk | ✅ | 26 of 64 | gate-19 = **357** |

**CI-green went 2 → 6. Full-scope-verified green stayed at 2.**

🔑 **The rules I write into briefs are written because I am prone to the error they
prevent — so they apply to my summaries first, not last.** A coordinator reads CI
status flags far more often than any single agent does, which makes me the *most*
exposed to a status flag that means less than it appears to.

✅ **Concretely: before reporting any app as green, run the check I demand of them** —
open the run's `COVERAGE:` line, and if the most recent run is a dependency or
security PR, take the number from a full-scope run instead (a `composer.lock`-only
diff scopes gate-19 out entirely and hands back a free green).
