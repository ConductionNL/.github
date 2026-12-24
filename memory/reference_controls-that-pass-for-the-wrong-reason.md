---
name: controls-that-pass-for-the-wrong-reason
description: "Two measured traps where a verification step reported success for a reason unrelated to what it claimed to test — inherited node_modules, and git check-ignore's negation exit code."
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-09T19:36:18.527Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Two controls, both measured on 2026-08-09 during the fleet gate programme, that
**reported the right answer for the wrong reason** — the failure mode that makes
a check useless without ever looking broken.

## 1. `node -e "require('ajv')"` passes from an INHERITED `node_modules`

An agent verified ajv was resolvable and got exit 0. **There is no global ajv.**
Node walks *upward* from the cwd, so the require resolved against a **parent
directory's** `node_modules` that happened to be an ancestor of the clone.

Real path in this environment:
`NODE_PATH=/home/rubenlinde/nextcloud-docker-dev/workspace/server/node_modules`

Without it, **gates 22 and 53 fail for the wrong reason** — and gate-53's
wiring failure has previously hidden 9 real findings (see [[dead-gates]]).

🔑 **A resolution check that walks up the tree is not scoped to the thing you
think you tested.** Run it from a directory with no ancestors in common with the
real dependency tree, or print `require.resolve()`'s absolute path — the path is
the evidence, the exit code is not.

Same shape as [[nc-autoloader-hijacks-app-namespace-in-container-tests]]:
a resolver silently answering from somewhere other than the tree under test.

### 1b. The same trap produced FOUR phantom gate defects — and a FALSE PASS
### inside the suite built to catch false passes (✅ .github#292)

`test_gate_45_to_55_acceptance.sh` was reported upstream as *stale* — "it
expects blocking where #250/#260/#280 deliberately made pre-existing orphans
advisory". **Both halves of that were wrong.** I ran it on a fresh clone of
`main` (`c51a225`, `rev-list --left-right --count` = `0 0`):

- **without `NODE_PATH`** → 4 failures
- **with `NODE_PATH`** → `ALL GREEN`, exit 0, 0-byte stderr

gate-53 is correct: the suite expects advisory **and the gate delivers it**.
With ajv unresolvable gate-53 fails **closed** (`refusing to run fail-open`),
so every downstream assertion describes a gate that never ran — D2/D3 flip
PASS→FAIL, the component name never appears, the WARN never surfaces.

🔑🔥 **Arm D1 still printed `ok`.** It expects `FAIL` and got `FAIL` — for a
completely unrelated reason. **A false pass inside the false-pass detector.**
That is why #292 makes it **abort (exit 2, zero verdict lines)** rather than
warn: a wiring fault must not be able to emit a verdict at all.

⚠️ I relayed the "stale suite" characterisation to an agent **without running
it**, and it was about to act on it. **Ask which run produced a finding before
repeating it.**

## 2. `git check-ignore -q` exits 0 when a **negation** matches

Used to confirm the `.gitignore` substring-glob fix (`**/*references*` matching
`PreferencesController.php`, paired with `!**/*references*.php` negations).
The control reported **4 of 6 paths "STILL IGNORED" when they were already
fixed** — because `check-ignore` exits 0 for "a pattern decided this path",
including a **negation** pattern, i.e. the not-ignored case.

Authoritative instruments instead:
- `git ls-files --others --exclude-standard`  (does the file show up as untracked?)
- `git status --porcelain --ignored`          (is it listed under `!!`?)

🔑 **Read what the exit code documents, not what its name suggests.** This is the
third confirmed instance of an exit byte carrying something other than a verdict
in this programme — see [[gate-19-count-returned-as-exit-status]].
**Read stdout; only stdout.**
