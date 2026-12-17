---
name: hydra-builder-what-exists-and-the-one-blocker
description: "hydra's build stage: the brokered tree->commit->branch->PR path is PROVEN (four 201s), the author agent cannot read the repo it writes into, and the ONE missing piece is a way to inject a credential into a stage command — which is an ADR decision, not a config tweak."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-13T08:43:48.275Z
  hub: evergreen-refs
  visibility: public
---

2026-08-13. hydra#546 (builder flow), hydra#547 (the blocker).

## 🔑🔥🔥 "hydra works" and "hydra builds" are DIFFERENT CLAIMS

The pipeline was complete around a **builder that did not exist**. `run-stage`'s
command is `scripts/run-hydra-gates.sh` and nothing else — it clones, lints and
labels. No agent, no file, no commit, no branch, no PR.

🔑 So **every verdict hydra ever wrote was `build:fail`, and none COULD have been
`build:pass`**: with no commit there is no diff, `--scope-to-diff` falls back to
a FULL-TREE audit, and the verdict measures the REPO's backlog. Three planix
issues about three different changes returned the identical nine gates. hydra#544.

## ✅ PROVEN: the brokered commit path (isolated probe, then reverted)

`make-tree → make-commit → make-branch → open-pr` = **four 201s**, real branch,
real commit, real file, real PR (hydra#545, closed + branch deleted). No
`git push`, no secret on the flow plane.

Design facts worth keeping:
- **The tree API accepts INLINE `content`** on each entry → no blobs, no base64,
  no aggregation barrier. The expression language has **no base64 op**, so the
  Contents API (`PUT /contents`, needs base64) is unusable from a flow.
- 🔑 **`"{{x}}"` alone is a WHOLE-PLACEHOLDER and KEEPS ITS TYPE**
  (`FlowTemplate::renderValue`) — an array crosses into a request body intact.
  `"[{{x}}]"` would stringify it. So have the agent emit GitHub's own tree shape.
- **A commit sha is NOT a tree sha** — `base_tree` needs `GET /git/commits/{sha}`
  → `.tree.sha`.
- `/git/ref/heads/X` (singular) returns an object; **`/git/refs/...` is a PREFIX
  MATCH returning an ARRAY** → `.object.sha` reads null.
- Create the branch **LAST**, pointing at an existing commit: a run that dies
  leaves no branch, and there is no concurrent writer to race `base_tree`.
- ⚠️ **`PUT /repos/*/pulls/*/merge` IS NOW GRANTED** (PO decision 2026-07-31) —
  my older note "brokered merge is forbidden" is STALE. hydra could self-merge;
  it deliberately does not.

## 🔴🔥🔥 THE BLOCKER: the author cannot read the repo it writes into

`hermiq.agent-step` = one turn, **no shell, no filesystem, no checkout**. It sees
only what the flow interpolates. So any change editing an EXISTING file is
unreachable: a tree entry **replaces a path wholesale**, so authoring a file it
has only partly seen DELETES every line it never saw.

✅ The agent refused correctly and named the eight files it needed — and spotted
*"migration is checked off as done but the mapper update is not, so the DB shape
may already differ from what tasks.md assumes."* An empty tree is a FIRST-CLASS
outcome; the flow ends with no branch and no PR.

**Nearly everything for the sandbox fix is already provisioned** (measured on the
running runner, not assumed):

    claude CLI in the image        ✅ /usr/local/bin/claude v2.1.229
    api.anthropic.com egress       ✅ already in RUNNER_ALLOWED_HOSTS
    anthropic credential           ✅ 16f12a19 `anthropic-cli`, apps [hermiq, openconnector]
    repo already cloned in sandbox ✅ every run-stage does it
    claude in RUNNER_STAGE_COMMANDS ❌ only scripts/run-hydra-gates.sh
    inject a credential as env     ❌ NO MECHANISM EXISTS

🔑 The last row is the real work and is **NOT a config tweak**.
`StageDispatchService` resolves an injectable credential ONLY as a forge token
for the clone (`forgeUser: x-access-token`). `HermiqWorkloadNode` says the
omission is DELIBERATE — the command child is denied the credential by design.
So it asks a policy question: **may a stage command hold a secret?** ADR
territory; do not quietly add an env var.

⚠️ `RUNNER_ALLOWED_HOSTS` governs the **LLM proxy, not general egress** — the
sandbox reaches github.com fine (`git ls-remote` works).

## 🔴🔥 MOST QUEUED ISSUES ARE UNBUILDABLE — the named change folder DOESN'T EXIST

    planix/openspec/changes/       404 — directory absent ENTIRELY
    procest/openspec/changes/      only `archive`
    openregister .../register-resolver-service  404 on BOTH main and development

`spec-gate` (hydra#541) checks the issue BODY **mentions** `openspec/changes/`,
not that the path **resolves**. 🔑 A mention is not an existence proof.

⚠️ **Content reads MUST carry `?ref={{base}}`** or they read the DEFAULT branch
while the build commits onto `{{base}}` — authored against one branch's spec,
committed onto another's tree. Symptom is an empty tree that looks exactly like
the agent declining.

## ⚠️ Flow-authoring traps that cost time here

- **`set-fields` takes `set` / `compute`, NOT `fields`** — the node's own
  docblock says "`fields` is NOT here. It is the plausible-looking name an author
  reaches for." I reached for it; the node silently set nothing and **the flow
  still SAVED** (the POST /api/flows path did not validate the config).
- **`POST /api/flows/{id}/run` takes `subject` / `context`, and NEITHER seeds the
  item json.** `openregister.sub-flow` DOES seed the child (`seedItems: $items`),
  and `trigger-manual` is `return $items;` — a pass-through. So test a worker
  flow THROUGH a sub-flow harness, which is also how it runs for real.

Related: [[or-flow-node-traps-that-report-completed]],
[[brokered-forge-path-traps]],
[[hydra-has-no-database-repo-is-the-record]].
