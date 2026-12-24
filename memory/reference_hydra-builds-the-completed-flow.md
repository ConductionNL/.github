---
name: hydra-builds-the-completed-flow
description: "hydra now builds code from a spec end to end — issue → agent edits a real checkout → commit → gates on its own diff → fixer pass → re-gate → pull request. The 33-node flow, what each fence does, and the four defects that only appeared when it was run."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-14T18:16:50.861Z
  hub: hub_platform
  visibility: public
---

2026-08-14. hydra #552 #553 #555 #556 #558 #559 #560, openregister #2467 #2486.

## ✅ 2026-08-14: EVERY NODE IN THE GRAPH HAS NOW CARRIED AN ITEM

Three runs, between them covering every path:

    opencatalogi#878 → PR #880   run-build → run-stage(fail) → run-fix(PUSHED)
                                 → run-regate(exit 0) → advance → build:pass
                                 → open-pr → dequeue → unlock → release
                                 → record-inputs → record-stage
    larpingapp#327   → PR #328   gates exit 0 → advance → build:pass
    portaliq#111     → PR #112   gates exit 1 → advance-failed → build:fail

🔑 **THE FIXER CONVERGES, MEASURED**: agent wrote 3 files → gates failed →
fixer changed **ONE** file (+5/−8) → re-gate **exit 0, 20 of 20 applicable
gates**. `run-regate` was the last node no item had ever travelled through.

🔑 **AND THE REPO FINALLY IS THE RECORD** — `hydra.json` written to the feature
branch, `cycle 1` derived from the (empty) record via `length` rather than
taken from the caller, carrying outcome, verdict, exit code, owner and
credential. Three commits tell the story: `feat(...)`, `fix(...): address the
gate findings`, `chore(hydra): record build = pass`.

## ✅ IT BUILDS. Proven in one run, every node firing in order

    derive → spec-gate → read-change → spec-exists-gate → claim-slot → lock-issue
    → run-build  exit=0 pushed 5 files
    → run-stage  exit=3   (gates, scoped to its OWN diff)
    → run-fix    exit=0 pushed 5 files
    → run-regate exit=1
    → advance-failed → open-pr http=201 → dequeue → unlock → release

openregister#1549 → **PR #2485**. An earlier full build wrote 11 files,
+981/−106, including a migration, handlers AND their tests.

🔑 The agent runs `claude -p` INSIDE the clone. `hermiq.agent-step` has no shell
or filesystem, so it could only ever be handed excerpts; the stage path clones a
real tree. Everything hung on ONE missing channel — `/run` had `credentialEnv`
and no repo, `/stage` had a repo and no credential (hermiq#209).

## The fences, none of which is the prompt

- **`llmCredentialId` is a THIRD credential.** `credentialId` is a host-locked
  proxy spent server-side; `resolveInjectable()` refuses that shape, so only an
  inject-only entry can reach the container. Per-command allowlist in the runner:
  a gates run in the same image gets nothing.
- **The agent is told not to run git, and that is a COURTESY.** Declaring `push`
  makes the runner withhold the forge credential from the command child and push
  itself behind `pushGuard` (branch `feature/<issue>/<slug>`, declared remote,
  `scope` paths, no dependency manifests).
- **`build:pass` / `build:fail` / `build:no-change`** — three outcomes, because
  the first two are claims about code that EXISTS.

## 🔴 Four defects that only appeared when it was RUN

1. **The change slug swallowed the issue body.** `split(body,'/')[0]` only
   terminates when another path segment follows — it usually does not. `change`
   became `p2-meeting-management` + a newline + prose, and the endpoint guard
   refused a control character. 🔑🔥 **`onError: continue` DID NOT COVER IT** —
   the refusal happens while the endpoint is RENDERED. **An error policy protects
   the CALL, not the ARGUMENTS.** Fixed with a chain of splits (no regex in the
   language). ⚠️ `applyCompute()` assigns IN KEY ORDER, so each `…Parts` must
   precede its `…Cut`; reversed, the chain silently yields EMPTY — and an empty
   slug builds `/contents/openspec/changes/`, a REAL directory that answers 200.
2. **A slot was lost, not borrowed.** Anything between `claim` and `release`
   ending — `onError: stop`, a crash, a timeout — strands it, and nothing reaps
   slots (locks have a reaper). Measured: held 4 hours. ⚠️ **The symptom is
   SILENCE**: a full pool routes to `stop-full`, a NORMAL outcome, so the flow
   reports `completed` every 5 minutes while dispatching nothing. Fixed with an
   opt-in `leaseSeconds` (or#2486) set to 5400. 🔑 **too SHORT is the dangerous
   direction** — it displaces a live builder and puts two runs on one issue.
3. **An honest "nothing to do" arrived as a crash.** The prompt invites an empty
   diff and the runner returns `pushed:false` explicitly-not-a-failure — but
   `run-stage` then checked out a branch that was never created. `built-gate`
   routes on `pushed`, never on the file count (`pushGuard` refuses by THROWING).
4. **A mention is not an existence proof.** `spec-gate` only checked the body
   MENTIONED `openspec/changes/`. planix has no such directory at all; procest
   only `archive`. Every such issue took a slot, a lock, a clone and 20 minutes of
   model time before the agent correctly declined. `read-change` asks the forge
   BEFORE the slot. ⚠️ Condition is `=== 200`, because under `onError: continue`
   a 404 leaves `status` ABSENT — `!== 404` would admit every failed lookup.

## 🔑 The fixer converges, and "no new failures" is the line that matters

    before  gate-1 gate-5 gate-14 gate-16 gate-49 gate-65   exit=6
    after          gate-5 gate-14                 gate-65   exit=3
    cleared: missing @copyright, 15 missing @spec, 2 missing try/catch
    NEW: none

🔑 A fixer that clears three and introduces two has CHURNED, not converged — and
the exit code cannot tell the difference, because it is a COUNT, so a wash looks
like progress. ONE pass, not a loop: a loop needs a counter and a cap, and the
failure mode is not a crash, it is a bill.

⚠️ **A repo-level gate makes `build:pass` UNREACHABLE.** gate-65 judges the
REPOSITORY's coding-standard adoption and fires on a clean diff, so no amount of
fixing moves the verdict on openregister. The prompt tells the agent to leave
such findings alone — asking it to "fix" one invites editing shared config to
silence a gate.

## 🔑🔥🔥 AN UNCHECKED `- [ ]` IN tasks.md IS BOOKKEEPING, NOT EVIDENCE

Picking a build target by counting unchecked boxes cost two full runs on
2026-08-14, both correctly returning `build:no-change`:

- **portaliq `portal-status-transitions`** — 3 unchecked, **0 done**, and the
  agent found it fully implemented and merged, naming the commit (`5434820`,
  PR #28) and walking every task's deliverable. The boxes were simply never
  ticked.
- **openregister `file-actions`** — already implemented on `development`; the
  earlier run only "worked" because it was pointed at stale `main`.

✅ **Select on ARTEFACTS instead**, which cannot be stale: pull the
`**files**:` lines out of `tasks.md` and test each path on the target branch,
then probe for the thing the task is supposed to introduce. For
`portaliq-mcp-adoption`: `lib/Mcp/ExampleToolProvider.php` still PRESENT
(Task 1 says delete it) **and** `x-openregister-mcp` occurring **0 times** in
the register JSON (Task 2 says declare it). Two independent positive checks.

⚠️ **The file-existence probe has an INVERSE blind spot**: a task whose job is
to DELETE a file reads as "done" when the file is missing and "outstanding"
when present — the opposite of every other task. Read what the task asks
before reading the probe.

## 🔴🔥🔥 THE PUSH SCOPE PUNISHED THE AGENT FOR DOING THE RIGHT THING

`push.scope` was `lib, src, tests, openspec, appinfo`. Everything else is
refused by `pushGuard` — **at the very end, after the whole model run**, so a
correct build is discarded at the last step and the cost is already spent.

Three files had to be added, each on measured evidence, not taste:

    openapi.json    coupled to appinfo/routes.php; the file-actions change's
                    OWN history has `5e6db44f1 … document file endpoints`
    CHANGELOG.md    43 tasks.md files org-wide name it in `**files**`
    README.md       65 tasks.md files org-wide name it — MORE than CHANGELOG

🔑 **The README case is the clearest.** `portaliq-mcp-adoption` deletes
`lib/Mcp/ExampleToolProvider.php`, and the README carried a whole section
documenting that file. The agent removed the prose (−33/+19) — and the push
was refused for it. **Seven minutes of model time and a correct
implementation across six other files, thrown away for documenting the code
it had just deleted.**

⚠️ The fence is still a fence: dependency manifests, `.github/workflows`,
`.forgejo/workflows` and shared config stay refused *whatever a spec asks
for*. What changed is naming three more files, not loosening the rule.

🔑 Ask of any scope list: **what does a competent engineer touch when doing
this work?** Docs are part of the work, not outside it.

## 🔴🔥🔥🔥 `build:pass` WAS UNREACHABLE FOR EVERY APP WITH A MANIFEST — ajv

`check_manifest.js` does `require('ajv/dist/2020')` and resolves it from the
SUBJECT first (the app repo owning the manifest), then cwd, then its own tree.
Right for a developer inside an app that has run `npm ci`. **A hydra stage
never installs app node modules**, so ajv is on none of the three paths, and
the gate correctly refuses to run fail-open — which means it FAILS:

    [gate-53] effective-manifest-crossref: FAIL — ajv not resolvable …

🔑 On portaliq#112 that was the **ONLY** failing gate on a clean
implementation, so the run exited 1 → `verdict-gate` → `run-fix` →
`advance-failed` → `build:fail`. **The verdict was a property of the IMAGE,
not of the code.** `verdict-gate` routes on `stage.exitCode === 0`, so
`advance` could never be selected.

✅ hermiq#215: `npm install --prefix /usr/local/lib/hydra-gates ajv
ajv-formats` at BUILD time (runtime fs is read-only — npm cannot even write
its logs). The prefix puts `node_modules` one dir ABOVE the gate package so
Node's upward walk finds it without `NODE_PATH`, and it survives the package
being re-cloned.

🔑 **A/B on the IDENTICAL tree** — same commit, same base, same
`COVERAGE: 21 of 21 applicable gates ran`:

    shipped image  gate-53 FAIL   exit 1
    fixed image    gate-53 PASS   exit 0

⚠️ **`$?` AFTER A PIPE IS THE LAST STAGE.** My first reading said `EXIT=0`
and it was **grep's** status. Capture into a variable before piping.

## Operational

⚠️ **Legacy lock tombstones block a rebuild forever** — 8 purged via
`DELETE /api/deleted/{uuid}` before the flow could re-run those issues.
⚠️ The env var `RUNNER_STAGE_COMMANDS` **overrides the image default**, so
allowlisting `claude` in code was not enough — the container had to be recreated
with it. ⚠️ Recreate the runner with BOTH tmpfs mounts (`/tmp` 2g,
`/app/scratch` 256m) and `--env-file` (values contain spaces).

Related: [[hydra-builder-what-exists-and-the-one-blocker]],
[[or-flow-node-traps-that-report-completed]],
[[hydra-has-no-database-repo-is-the-record]].
