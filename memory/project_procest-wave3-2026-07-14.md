---
name: procest-wave3-2026-07-14
description: "Wave-3 (post-workup) build — 12 PRs merged across procest/nc-vue/OR/openconnector/hermiq; leaf adoption, integrations via openconnector, AI via hermiq"
metadata:
  node_type: memory
  type: project
  originSessionId: ad29523e-cd5b-404e-8510-bb904a56590c
  hub: hub_programmes
  visibility: public
---

# Procest wave-3 — COMPLETE 2026-07-14

Follow-on to the 108-feature workup (procest#199) after wave-2's 14/14. User picked 7 tracks and
mandated: **integrations → openconnector, AI → hermiq; procest stays a thin consumer.**

## Merged (12 PRs)
**procest** — process-mining-bottlenecks **#209** (dwell/bottleneck/rework/throughput over the
`statusRecord` register; dashboard uses ONLY nc-vue chart leaves) · bag-location-save-validation
**#210** · ncvue-w2-leaves-adoption **#211** (published nc-vue **beta.211** first — beta.210
predated the features) · iv3-taakveld-2023-refinement **#212** (official 2023 BBV codes; deprecated
parents keep trend continuity) · **#213** test-bootstrap fix (below) · subsidie-settlement-case-costs
**#214** · case-assistant-via-hermiq **#215** (thin consumer + mounted CaseDetail panel)
**hermiq** — case-assistant-surface **#67** (`POST /api/assistant/converse`, tool-free)
**openconnector** — kiss-kcc-bridge **#157** · open-formulieren-intake **#160**
**openregister** — scheduled-report-email-delivery **#391** · migration-mapping-packs **#394**

## 🔥 Lessons (evergreen)
- **The "IRootFolder regression" was NEVER a regression** (procest#213): `nextcloud/ocp`'s installer
  symlinks `vendor/nextcloud/ocp/OCP → /var/www/html/lib/public` inside the live NC container. Agents
  **rsync'd that vendor/ into a bare php:8.3-cli container** where the target doesn't exist → dangling
  symlink; `composer install` no-ops on an "already satisfied" vendor so it survived → misleading
  "class not found" 100 lines deep, mislabeled a code regression by 3 agents in a row. Fix: `tests/bootstrap.php`
  now fails fast with a diagnostic. **Rule: rsync vendor/ THEN `rm -rf vendor && composer install`, or verify the symlink.**
  Clean install ⇒ procest 1346/1346 green all along.
- **"Pre-existing failures" must be PROVEN, not asserted**: for OR#394 I diffed the failing-test NAMES
  against a pristine `origin/development` baseline worktree. A filter mismatch (`BootstrapFactoryChain`
  vs `BootstrapTest`) initially made an env-dependent failure look like MY regression. Run the same
  filter on both sides, diff names, not counts.
- 🔒 **hermiq empty tool-list = FAIL-OPEN** (hermiq#67): `ToolLoop` treats empty `Agent.tools`/`selectedTools`
  as "every discovered tool allowed" — exactly hermiq#57's class. The assistant pins `tools: ['__none__']`
  (sentinel matching no tool id) with a unit test asserting `ToolLoop::listAgentFunctions()` stays empty.
- **OR handoff v1 has NO system-user lane** (`HandoffLifecycleListener`): an automated webhook CANNOT
  complete a handoff. open-formulieren-intake therefore auto-maps to a `mapped` queue and exposes an
  authenticated endpoint for the final case creation (intake-clerk model).
- openconnector inbound-webhook HMAC secrets are stored **plaintext in `configuration.webhookSignature.secret`**
  (3 existing webhooks do this); ICrypto is reserved for asymmetric API keys/private keys.
- Docker Desktop can be down in WSL → `docker` "not found". Start it: `nohup "/mnt/c/Program Files/Docker/Docker/Docker Desktop.exe" &`,
  daemon up in ~5s. OR phpunit needs `-d memory_limit=4G` (default 128M OOMs on TextExtractionServiceTest).
- Agents die at **session limit** AND **monthly spend limit** — both leave the worktree intact; resume
  from worktree state, or (cheaper for the last mile) finish the mechanical ship steps yourself.

## Follow-ups filed, not built
nc-vue import-wizard UI for migration packs; proprietary vendor migration packs (Decos/Centric — not
fabricated); assistant tool-execution (deliberately out of scope); BRK/WOZ adapters; DSO/SWR, DMN,
CMMN, iWMO/iJW, FSC, Haven/K8s, systematic WCAG audit (see workup doc §deferrals).
