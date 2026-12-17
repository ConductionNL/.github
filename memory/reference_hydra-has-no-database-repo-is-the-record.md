---
name: hydra-has-no-database-repo-is-the-record
description: "Hydra has NO database — the repo is the source of truth and the audit trail: an issue is always about an OpenSpec change, and hydra.json sits beside that change carrying the agents' stats and findings. OpenRegister is the ENGINE and lock/run ledger, never the store."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-12T18:53:17.936Z
  hub: or-gotchas
  visibility: public
---

2026-08-12, corrected by Ruben mid-session after I asked the wrong question
("where should findings live in OpenRegister?").

## The architecture

🔑🔥 **Hydra has NO database.** The REPOSITORY is the source of truth and the
audit trail:

- an issue is **always** about an OpenSpec change;
- each change lives in a **folder in that app's repo**;
- **`hydra.json`** sits beside it, where agents dump their stats and findings
  for the spec they were working on — source of truth AND auditability.

**OpenRegister is the ENGINE and the lock/run ledger. It is not the store.**
Nothing in hydra's flow set writes a finding to it, and nothing should.

✅ Confirmed in the flows themselves: `hydra-record-stage` reads the record with
`GET /repos/{{repo}}/contents/{{recordPath}}?ref={{branch}}` and commits it back
through **blob → tree → commit → ref**. `hydra-file-findings` explodes the
reviewer's list, filters to open WARNING/SUGGESTION, and files one forge ISSUE
each — it never stores an object.

⚠️ The earlier note "hydra acts on git; it remembers in OpenRegister" is
**half wrong**. It acts on git AND remembers in git. OR holds locks, runs and
the engine — not the record.

## What this cost

`Hydra Triage` — the pipeline's ONLY enabled entry point — triggered on
`object.created` scoped to register `hydra`, schema `finding`. Measured:

    registers matching 'hydra'      hydra-cache, openbuild-hydra-console-production
                                    — NO register with slug `hydra`
    `finding` objects, any register 0
    flows writing findings to OR    none

🔑 **Unfireable by construction**, and it sat *enabled with 0 runs* — which is
indistinguishable from "enabled, no work yet". Run counts across the set: lock
reaper 757 (a heartbeat), sequencer 2, applier-proof 1, **everything else 0**.

⚠️ It also had **no flow file** — DB-only and unversioned, so a re-seed would
have deleted the one enabled entry point silently. Fixed: hydra#536 versions it
as `trigger: manual` (a WORKER invoked by sequencer/dispatch, like
`hydra-file-findings` and `hydra-record-stage`), and the live row was updated to
match.

## 🏁 `hermiq.workload-step` HAS now executed through the engine

hermiq#185 recorded it as never engine-executed. Proved otherwise live, using
the issue's own no-sidecar option — a flow whose workload config omits
`repo`/`ref`/`command`:

    t1 | openregister.trigger-manual | completed |
    w1 | hermiq.workload-step        | failed    | A workload step needs a repository.

The engine RESOLVED the type, DISPATCHED into it, the node's own guard fired,
and the run STOPPED (`openregister.end` never ran). The run's own status was
`stopped`, which alone says nothing — 🔑 **read the step rows, not the run
status.**

⚠️ Still unproven: the clone-and-execute path (needs repo + sidecar +
credential).

✅ **`FlowNodePreflight` is ADVISORY, not enforced at save** — it is a
controller endpoint for inspecting a document you are not writing. That is why
an invalid flow can be persisted, and it is what makes the run-time guard test
possible.

⚠️ **hermiq's LLM path WORKS** — `hermiq-llm-runner` serves `/run` with
`provider=anthropic model=claude-opus-4-8`, exit 0, called hourly. I first
blamed Ollama (bound to `127.0.0.1:11434`, unreachable from containers, and
hermiq's `defaultmodel` naming a model it does not have). **That is a red
herring for the agent path** — measure the runner's log before blaming the
model server.

## ⛔ RETRACTED — "the credential broker is EMPTY" was FALSE

I wrote here that the broker held **0** objects and called it THE blocker.
**Wrong.** See the false-absence section at the foot of this file: the
credentials exist in register `credential-broker` (**2437**) / schema
`brokeredcredential` (**4354**), `GET /api/credentials` returns **15**, and
`35327e7a-…` — the very uuid `run-stage` declares — **is one of them**.

The real blocker was the brokered-async 409 below, fixed in openconnector#1233.

⚠️ What survives from the original note: the ExApp fetches hydra's private TOOL
TREE through the broker so no forge secret enters the container, and
`hermiq-llm-runner`'s env holds no forge token (only `APP_SECRET`) — which is
the design, not a gap.

⚠️ **I was wrong twice before landing on this.** First "no model server"
(Ollama — a red herring; the runner uses `provider=anthropic`). Then "nothing
reads findings into the pipeline" — **`hydra-sequencer` IS the intake**:
`find-work` polls `/search/issues` for
`org:ConductionNL is:issue is:open label:"build:queued"` with `per_page=1`, and
**4 issues are queued right now**. Read the flow's own nodes before theorising
about what is missing.

## 🔴🔥🔥 EVERY flow call against a BROKERED source returned 409

`openconnector.source-call` fans out through `CallService::callAsync()`
**unconditionally**, and `BrokeredCallService::assertScopeGuards()` refuses
async dispatch by design — *"the brokered call is synchronous in-process"*.
That refusal becomes a **persisted synthetic 409 CallLog**, not a throw, so it
reads as a source problem rather than a dispatch-mode one.

    c1 | failed | … 409 (credentialRef does not support asynchronous dispatch
                  (v1 scope) — the brokered call is synchronous in-process.)

🔑 hydra's forge source IS brokered, and `find-work`, `describe-repo`,
`advance` and the record read all sit on that node — **the entire forge path**.
✅ Fixed openconnector#1233 (`2f81d80c`): a brokered source takes the
synchronous path and returns an already-settled promise. Detection errs WIDE on
purpose (passed config OR the source's own configuration) — a false positive
costs parallelism, a false negative restores the 409; the risks are not
symmetric.

## 🔴🔥 TWO credentials are needed; hydra references ONE

The provider catalogue draws a line the wiring does not:

- **`github`** — host-locked **PROXY**. `resolveInjectable()` returns null BY
  DESIGN; the secret never leaves OpenRegister. For the Source's API calls.
- **`github-push`** — **`inject_only: true`**, no baseUrl/allowRules;
  `request()` denies it. For `run-stage`, because *"git speaks the smart-HTTP
  pack protocol… a pushing stage has had no compliant credential home at all."*

🔑 **A proxy credential cannot be injected and an inject-only one cannot be
proxied**, so pointing both at one uuid fails whichever it names — independent
of that uuid not existing. Corrected in the flow's `$bindings` (hydra#539).

⚠️ `DoriathCredentialStore::lookupRow()` uses `getByNameForApplication($uuid,…)`
— the secret is keyed by **name == the credential object's uuid**. doriath's
entries are named `GitHub` / `SSH Deploy Key`, so they were made in doriath's UI
and **the broker cannot find them**. Supported path is `POST /api/credentials`
→ `mint()`, which needs the token value. ⛔ The catalogue demands a
FINE-GRAINED, ONE-repo, `Contents: Read and write`, **NOT `Workflows`** token,
proven by a write-probe that must be REFUSED — *"a 201 means the token is wrong
and MUST be revoked instead of stored."* Not an unattended action.

## ⚠️ `<app>` in info.xml is INVALID and UNENFORCED

CI validates against `raw.githubusercontent.com/nextcloud/appstore/master/…/info.xsd`
(NOT `apps.nextcloud.com`). That file defines **no `app` element** (`grep -c` →
0), and NC's `DependencyAnalyzer` analyses only architecture/commands/databases/
libraries/OS/php/server/serverVersion — **no app analysis**. Zero of 56 shipped
apps use it. So openconnector's *"`<app>openregister</app>` is a HARD
dependency"* comment cites a mechanism that does not exist; the conclusion
(min-version 32) still holds, the enforcement never did. openconnector#1234.

## 🔑 ISSUE ↔ SPEC: designed at both ends, carried at neither (hydra#538)

- **issue → spec** the body names `openspec/changes/<slug>/`
- **spec → issue** `hydra.json` has an `issue` field — **blank in all 3 files**
- convention confirmed from the repo: every `hydra.json` is at
  `openspec/changes/<slug>/hydra.json`

But `derive` computes only `repo`/`repoSlug`/`issueNumber`, **`hydra-record-stage`
is invoked by NOBODY**, and `recordPath` is set **nowhere**.

⚠️ The expression language has `upper lower trim split join replace now` and
**NO regex** — but `compute` keys CHAIN (`applyCompute()` assigns per key in
order), so a split-based derivation works.

## The chain, as it actually stands

    ✅ 11 definitions node-form, guard green, CI-wired with a positive control
    ✅ Hydra Triage versioned; its unfireable object trigger removed (hydra#536)
    ✅ hermiq.workload-step DISPATCHES and its guard fires through the engine
    ✅ forge intake exists and has work waiting (4 issues `build:queued`)
    ✅ brokered-source 409 fixed (openconnector#1233)
    ❌ NO OpenRegister `credential` object exists — the broker resolves
       credentialId to one, and there are ZERO. doriath HAS the GitHub secret;
       the bridge to it was never built. hydra#537
    ❌ issue↔spec never threaded through the flows. hydra#538
    ❌ dispatch + sequencer disabled (and would fail at the credential anyway)

⚠️ **Deployment note:** the dev instance runs openconnector from the SHARED
checkout on a feature branch, not `development` — so a merged fix is NOT live
there until that checkout moves. Do not read "merged" as "verified live".

Related: [[or-flow-parity-programme]],
[[a-guard-cited-as-authority-that-never-ran]],
[[2026-08-09-handover]].

## 🔴🔥🔥🔥 I MANUFACTURED THE SESSION'S HEADLINE BLOCKER WITH A WRONG LOOKUP

I reported *"no OpenRegister credential object exists — ZERO"* and handed it up as
the one thing blocking the pipeline. **Both credentials existed all along**, in
register `credential-broker` (**2437**) / schema `brokeredcredential` (**4354**):

    35327e7a-…  github       "Hermiq PAT"    apps=[hermiq, openconnector, openbuild]
    55003b23-…  github-push  "Hydra builder push"           apps=[hermiq]

`35327e7a-…` is **exactly the id the flows reference**. `GET /api/credentials` → 15.

🔑🔥 **I queried `/api/objects/hermiq/brokeredcredential`. The register is
`credential-broker`, not `hermiq`.** A wrong register returns **HTTP 200 with
`total: 0`** — success-shaped emptiness.

✅ **THE TELL:** a nonexistent register/schema pair returns **404**
(`hydra/finding` does). A pair that resolves but is genuinely empty returns
**200 total=0**. **Print the STATUS CODE, and treat 200-with-zero as
"prove it with a control", not as an answer.**

🔑🔥🔥 **I already held the refutation.** My own measured 409 said
`credentialRef does not support asynchronous dispatch` — to emit that, the
broker must have RESOLVED the credential. A missing credential cannot complain
about dispatch mode. I read past it because it agreed with what I expected.

⚠️ **`oc_openregister_objects` IS EMPTY** — objects live in per-schema MAGIC
TABLES. Any `select … from oc_openregister_objects` returns nothing and looks
like a measurement. Use the API. A control against a schema known to hold rows
(`2437/4354` → 15) catches this instantly; mine returned empty and that failing
control is what exposed the whole class.

✅ Audited the session's other absence claims under control, all hold:
nothing invokes `hydra-record-stage`; `recordPath` appears in 2 nodes, both
READS, never set; no register with slug `hydra` (404, and the `credential-broker`
control returns 1).
