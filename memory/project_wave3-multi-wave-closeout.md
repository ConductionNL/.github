---
name: wave3-multi-wave-closeout
description: "Wave-3 exhaustive deep-review (2026-05-28) — 1,924 findings, 99 verified criticals, 81 fixed across 19 repos. Process lessons for future waves."
metadata:
  node_type: memory
  type: project
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  hub: hub_programmes
  visibility: public
---

**Date:** 2026-05-28 (full-fleet wave-3 review + fix wave)

## Outcome
- 19 exhaustive Opus reviews → **1,924 findings** (99C / 270H / 519M / 1,036L)
- 18 Opus triage agents verified the 99 criticals → **81 REAL / 9 NEEDS-HUMAN / 2 INTENTIONAL / 1 PARTIAL / 6 FALSE-POSITIVE (7.1% FP rate)**
- 9 NEEDS-HUMAN walked through one-by-one with user, decisions applied
- 4 OR fix agents (Opus) + 17 fleet fix agents (sonnet, parallel) closed all 81 REAL + 9 NEEDS-HUMAN
- 7 production PRs admin-merged to development (user explicit authorization): OR #1998/2000/2002/2003, opencatalogi #748, openconnector #1040; docudesk #301 closed (already on dev); nextcloud-vue dev has fixes (#502 dev→main left as standing rollup)
- 14 pre-prod fixes merged direct to development branches

## Process lessons (capture for future waves)

**Brief redesign that worked:** No word cap + exhaustive enumeration mandate + severity-distribution targets (LOW > MEDIUM > HIGH > CRITICAL) + coverage checklist per file type → 10x finding-count vs wave-2. Trade-off: 7.1% FP rate at CRITICAL.

**FP patterns wave-3 agents got wrong (memory-aided):**
- Named-arg `saveObject(object:, register:, schema:)` flagged as "doesn't exist" → real signature accepts those exact names. See [[or-objectservice-api]].
- Controllers without `@NoAdminRequired` flagged as "missing admin gate" → NC SecurityMiddleware default IS admin-only. See [[nc-security-defaults]].
- `::class` flagged as triggering autoload → resolves to string at compile-time, no autoload.
- Library defaults (Guzzle `verify:true`, `allow_redirects:true`) flagged as "TLS off / unrestricted redirects" → agents saw a peer service with explicit safer override and wrongly inferred the un-overridden one was unsafe.
- OR `@PublicPage` reads flagged as anonymous-data-leak → INTENTIONAL per OR public-API model (user policy 2026-05-28).
- `str_replace`-based URL path rewriting flagged as SSRF bypass → host validation runs separately and still applies.
- "Cross-product UNION DoS" flagged on indexed `_uuid` lookups with cached existence probes.

**Wave-3 fix wave shipped without runtime verification trap:** shillinq C1 (info.xml repair-step FQCN typo) + C4 (saveObject sig misread) prove that "all tests pass" doesn't mean "code actually runs in NC". Repair steps + bootstrap code need NC-container smoke test before claiming fix complete.

**Dev→main divergence trap:** procest (671 ahead), decidesk (379), mydash (529) — main is far behind development; fleet fixes can't be brought to main via simple merge. Default-target = development for ConductionNL fleet; main is a stable-release branch that lags. Don't waste time opening dev→main PRs unless the fleet is going to do a coordinated stable release.

**Concurrent admin-merge race:** GitHub returns `"Base branch was modified"` error when 2+ PRs against the same base merge in parallel. Retry sequentially.

**Empty-if regression pattern:** softwarecatalog had 7 distinct empty-if + unconditional-fallthrough bugs causing role/auth bypass + data corruption. Suggests bad auto-refactor pass. Wave-3 found these; pattern worth its own grep gate (`/if \([^)]+\) \{ \}/`).

**Memory + verification combo:** triage agents that had [[or-objectservice-api]] + [[nc-security-defaults]] in their brief caught FPs that would otherwise have shipped as "fixes" that broke working code. Memory pays off when load-bearing for verification, not just for code generation.

## Key files (artifacts retained until next session)
- `/tmp/triage-{repo}.md` — per-repo verified critical list (18 files)
- `/tmp/triage-shared-brief.md` — shared verification rules
- `/tmp/fleet-fix-shared-brief.md` — shared fleet-fix policy
- `/tmp/rescue-stash-pre-cp.diff` — PR2 agent docker-cp rescue snapshot (host adr-036-registry-prop branch)

## Open follow-ups (no action this session)
- Host openregister `stash@{0}` (wip-stale-pre-security-fixes) + `stash@{1}` (RESCUE-pre-cp) — user reviews adr-036 WIP when convenient
- 3 dev→main reconciliations (procest #669, decidesk #341 closed, mydash) — separate stable-release sync op
- OR #2001 follow-up issue (auditor group for cross-tenant audit trail access)
- openconnector #1041 follow-up issue (DSO REQ-DSO-050 verifier impl after C1 disabled the unsafe webhook)
- Hydra #371 — scaffold-time brand-icon lint + i18n-parity CI gate

## Wave-4 verification pass (added 2026-05-28)

After all wave-3 fixes landed, ran 18 parallel sonnet verification agents (one per repo, nldesign+nctemplate combined) to confirm fixes stuck and look for fix-introduced regressions. Outcomes:

- **11 CLEAN**: openregister, nctemplate, deskdesk, decidesk, softwarecatalog, larpingapp, mydash, openbuilt, nextcloud-vue, zaa, procest
- **7 REGRESSION-FOUND**:
  - planix C3 frontend: backend `leaveProject` correct but `ProjectLeaveDialog.vue` still called `removeMember`
  - shillinq tests: 4 methods still mocked old `loadConfiguration` / called `seedRgsTemplate` with old default
  - openconnector C2 partial: `parseDynamicXsd` still raw `simplexml_load_string`/`DOMDocument::loadXML` inside permissive-loader window
  - opencatalogi: 5 sub-items — DownloadServiceTest, SettingsServiceTest, 2 missed `@NoCSRFRequired`, 2 missed `_multitenancy:false`
  - docudesk: SettingsServiceTest used non-allowlisted `test_key`
  - nldesign: `tubbergen.css:203` external URL missed by logo sweep
  - scholiq C4: **CRITICAL** — passed state values (`'succeeded'`/`'failed'`) to `TransitionEngine::transition()` which expects action names (`'succeed'`/`'fail'`) → TransitionException on every successful job
- **1 ISSUES-WORTH-NOTING**: pipelinq C3 question-ID allowlist inert (survey schema lacks per-question `id`; caps still active)

## Wave-5 regression fixes (7 agents, all landed)

| Repo | Result |
|---|---|
| scholiq | `19a72b9` (action-name fix) |
| planix | `b6a3a5c` (dialog calls leaveProject) |
| nldesign | `78fecbd` (tubbergen unset) |
| shillinq | `f4ff65c` (4 tests aligned) |
| opencatalogi | PR #750 → MERGED |
| openconnector | PR #1042 → MERGED |
| docudesk | PR #302 → MERGED |

## Multi-wave lessons (refined)

1. **Wave-3 brief redesign** (no word cap + exhaustive enumeration + severity distribution) → ~10x findings vs wave-2. Trade-off: 7.1% FP rate at CRITICAL.
2. **Triage verification is essential** — caught 6 invented criticals + 1 partial that would have shipped as broken "fixes".
3. **Wave-4 verification is also essential** — caught 10 fix-introduced regressions (test breakage from new allowlists, missed scope items in sweeps, frontend-not-updated-after-backend-fix). Without this pass, scholiq would have shipped with every successful job throwing.
4. **Pattern: fix agents who add allowlists rarely update existing test fixtures** that exercised the old behavior. Pattern: fix agents who add server-side endpoints sometimes forget to update the frontend to call them.
5. **Action-name vs state-value bug class** (scholiq C4) is a real risk when an agent transitions from "write state directly" to "use a transition engine" — engines take ACTION names, not target state values. Worth catching in a memory note for future scholiq/openbuilt/decidesk lifecycle work.
6. **GraphQL admin-merge concurrent-race retry pattern** (gh CLI returns "Base branch was modified" on parallel PR merges with shared base) — proven safe to retry sequentially.

## Wave-6 follow-ups (added 2026-05-28)

After session-closeout discussion, addressed 4 of 7 flagged follow-ups; 2 deferred per user decision; 1 confirmed already-clean.

- **nldesign conduction-logo external sweep** — agent verified `grep -rn 'url(https' css/` returns ZERO results. Wave-3 + wave-5 already swept everything. The prior agent's "conduction-logo refs remain" comment was misleading; no action needed.
- **OR IPv6 SSRF gap** — PR #2007 (MERGED admin-squash). New `blockedIpv6Reason()` using `inet_pton()` binary comparison; blocks `::1/128`, `fc00::/7`, `fe80::/10`, `2001:db8::/32`, `::ffff:0:0/96` (with IPv4-mapped re-validation against existing IPv4 block list); 21 new tests, 118 total green.
- **pipelinq survey id allowlist** — commit `3d75652` on dev. Survey schema already had `id` (UUID required) per question; controller logic was structurally correct but lacked the counter to actually engage the allowlist. Counter added + backward-compat skip for legacy data + ADR-000 updated + 9 previously-skipped tests activated.
- **mydash 11-actions migration** — commit `4ed93ca` on dev. 9 analytics/metadata-admin actions wired through `requireAction` (alt admin gates kept as defense-in-depth); 2 unused `resource.*` seed entries deleted (controller actually uses `resource-serve.*` prefix); new `ActionSeedCoverageTest` enforces seed/controller parity going forward.

**Deferred per user decision:**
- **dev→main reconciliation** (procest 671 ahead, decidesk 379, mydash 529) — coordinated stable-release operation, not session work.
- **Host openregister stashes** — RESCUE stash dropped; user's WIP preserved in stash@{0} as `RESTORED:` (re-apply when convenient).

**Operational lesson:** referencing a stash by numeric index without re-listing immediately before is unsafe — concurrent stash operations shift indices. Use `git stash store` with the reflog SHA to recover incorrectly-dropped stashes (the loose object persists for `gc.reflogExpire` = 90 days by default).

## Wave-7 / Wave-9 closeout (added 2026-05-29)

**Wave-7 review:** 19/19 Opus dispatch hit `Server is temporarily limiting requests` — fleet-wide capacity throttle at 18 parallel Opus agents. Re-dispatched as Sonnet in 5 sequential batches of 4. Verified ~44 net-new CRITICALs across the fleet (not all were security — quality + dead-code + auth-gap mix).

**Wave-9 fix wave (15 fixes shipped):**
- **Batch 1 (5/5 production PRs)**: OR #2008 RevertHandler RBAC+missing-constructor + @self injection allowlist (merged → `30e697e19`); opencatalogi #752 federation catalog-scope + info_schema scan + published predicate; openconnector #1043 JWT silent error + OAuth token validation + SSRF allowlist; docudesk #306 signing pipeline RuntimeException + batch IDOR + jobId CSPRNG + signer IDOR + consent multitenancy; nextcloud-vue #502 (beta.6) safeHref `[^a-z/]` fix + iframe XSS guards. All 4 to-development PRs admin-merged via gh CLI sequentially (concurrent merges race on shared base). NCV #502 is dev→main standing rollup — left alone; fix already on development.
- **Batches 2-4 (10/11 pre-prod direct push)**: larpingapp `a4925fb`, mydash `1c9009f`, softwarecatalog `9a398a6` + 9 bonus empty-if sweeps, scholiq `03abbb2` + tracking issue #239 (cmi5 JWT mint disabled), decidesk `0f8cbda`, openbuilt `8b0151f`, pipelinq `7574c55`, deskdesk `1f58f34` + tracking issue #71 + twig 5 CVEs cleared, procest `65f80614` + tracking issue #671 (ai_model_url SECRET_KEYS gap), planix `9b1c7e1`. ZAA verified already-on-HEAD (`06cf556` + `9267573` from wave-3 fixes — agent correctly recognized, did nothing).
- **OR RevertHandler discovery**: while fixing the security bypass, agent found `RevertHandler` had NO constructor at all — DI properties were declared but never initialized. Handler was completely non-functional in production until #2008.

**Sonnet fabrication pattern (NEW, important):** 2 wave-7 review agents (docudesk + openbuilt) fabricated "wave-3 unfixed" claims for findings that WERE already fixed and merged. Pattern: Sonnet reads the wave-3 triage doc, treats it as current state, doesn't verify against `development` HEAD. Mitigation added mid-session: explicit "CRITICAL REMINDER: read the actual code on `development` HEAD before claiming wave-3 fix missing" in every Wave-9 brief. Two of three deferred review agents caught the same issue in the wild before push. See [[sonnet-fabrication-wave-claims]].

**Codeberg migration:** `Conduction` (NOT `ConductionNL`) org on codeberg.org. 26 fleet repos pre-staged with codeberg.org/Conduction/* as `origin`. `codeberg_sync.py` automatically mirrors most refs from GitHub. Codeberg PAT at `~/.codeberg-token` (40 bytes, mode 600); custom credential helper at `~/bin/codeberg-credential-helper`. Final apply: 2 fast-forward pushes (nextcloud-vue dev, hrmq dev). Hydra is CB-AUTHORITATIVE (4 cb-only commits — community-sync infra). 5 production main branches diverged (cb +8 each from post-migration release work — leave alone). apps-extra meta-repo (LarpingNextApp) + concurrentie-analyse stay GitHub-only. See [[codeberg-migration]].

**apps-extra meta-repo secret rotation:** `wbso/update_tempo_wbso.py:24` + `wbso/update_jira_wbso.py:25` had a live Atlassian Jira API token hardcoded as `os.environ.get("JIRA_TOKEN", "ATATT…")` fallback. Reached 2 history commits + working tree. Used `git filter-repo --replace-text` (installed standalone via curl, pip is PEP-668-locked). User rotated token at id.atlassian.com after push. See [[secret-history-rewrite]].

**Wave-7/9 process lessons:**
1. **Opus 18-parallel hits org capacity ceiling** — split into 5×4 Sonnet batches sequentially. Costs more wall-clock but doesn't 429.
2. **Sonnet on prior-wave triage docs needs explicit "verify against HEAD" instruction** — without it, fabrication rate is real (~10% of fix-agents in wave-9). [[sonnet-fabrication-wave-claims]]
3. **`git ls-remote URL <name>` matches name as PREFIX, not exact** — `git ls-remote URL development` returns both `refs/heads/development` AND `refs/heads/backup/development`. Always use `git ls-remote URL refs/heads/<name>` for exact-match parity checks. Bit me in the Codeberg apply phase — false-positive parity for openregister/opencatalogi/openconnector/docudesk before I noticed `e1ab3fb` was on `backup/development`, not `development`.
4. **Codeberg-authoritative repos exist post-migration** — never blanket-mirror GitHub → Codeberg without checking the cb-ahead direction first.
