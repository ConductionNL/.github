---
name: codeberg-migration
description: "RETIRED (2026-08-19): Forgejo/Codeberg support dropped entirely — GitHub (ConductionNL) is the single forge again. Historical migration state below is superseded."
metadata:
  node_type: memory
  type: project
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  modified: 2026-08-19T20:49:43.051Z
  hub: hub_git-safety
  visibility: public
---

# ⛔ SUPERSEDED — Forgejo/Codeberg support DROPPED (user, 2026-08-19)

The fleet went back to GitHub as the only forge. Consequences:
- All PRs, merges, releases, CI: github.com/ConductionNL/* only. No codeberg mirroring, no codeberg_sync, no Forgejo API paths.
- Skills that offer "GitHub or GitLab or Codeberg/Gitea/Forgejo" — always take the GitHub path for Conduction work.
- ⚠️ Some LOCAL checkouts may still carry stale codeberg remotes from the migration era (26 repos once had codeberg origins) — verify `git remote get-url origin` is github.com before pushing anywhere. Programme clones under ~/shillinq-prog verified GitHub (2026-08-19).

Everything below is the historical 2026-05 migration record, kept for archaeology only.

---

**Date:** 2026-05-29 (post-wave-9 migration verification)

## Codeberg org topology

- **Org slug:** `Conduction` (NOT `ConductionNL` — GitHub uses ConductionNL, Codeberg uses Conduction). Easy to typo.
- **Auth:** PAT at `~/.codeberg-token` (40 bytes, mode 600). Custom credential helper at `~/bin/codeberg-credential-helper` reads the file and outputs `username=token\npassword=<pat>` (Gitea accepts any non-empty username when the password is a PAT).
- **Git config:** `git config --global credential.https://codeberg.org.helper /home/rubenlinde/bin/codeberg-credential-helper` — scoped to codeberg.org so it doesn't conflict with the gh CLI credential helper for github.com.
- **SSH:** known_hosts has codeberg.org, but no SSH config; HTTPS+PAT is the working path.

## Fleet state (26 pre-staged repos)

These repos have `codeberg.org/Conduction/<name>.git` as their LOCAL `origin` in `apps-extra/`:

app-versions, decidesk, design-system, deskdesk, docudesk, doriath, financeq, hrmq, hydra, larpingapp, mydash, nextcloud-app-template, nextcloud-vue, nldesign, openbuilt, opencatalogi, openconnector, openregister, pipelinq, planix, procest, purchaseq, scholiq, shillinq, softwarecatalog, zaakafhandelapp.

**NOT on Codeberg:** `apps-extra/LarpingNextApp` meta-repo, `concurrentie-analyse/market-intelligence` (LFS budget), `Softwarecatalogus` (VNG-internal), `SovereignWorkplace`, `conduction-theme`, `keycloak-nextcloud`, `n8n-nextcloud`, `nextcloud-app-template`(?), `openklant`, `opentalk`, `openwoo-app-website`, `openzaak`, `tilburg-woo-ui`, `valtimo`, `wbso`, `ggm-openregister`, `govapp`, `open-webui-nextcloud`, `timetracking`.

## Auto-sync mechanism

- `codeberg_sync.py` (path implied by user — exact location not confirmed) periodically mirrors GitHub `development` (and likely `beta`) refs into Codeberg.
- Mains are NOT auto-synced — see "divergence" below.
- WIP/feature branches are not auto-synced — only canonical refs.

## Divergence patterns (do not blanket-overwrite)

**Codeberg-authoritative repos** — Codeberg has commits GitHub doesn't:
- **hydra**: `21136b9`, `8dc8e45`, `925bba4`, `50ed9df` (4 cb-only commits — community-sync infra: POST/PUT distinction for Forgejo, scripts for .github fallback propagation). Any future GH→CB push for hydra MUST merge through these or skip dev.

**Production main branches: TRUE divergence** (don't sync without coordination):
- openregister main: gh +1, cb +8
- opencatalogi main: gh +1, cb +8
- openconnector main: gh +1, cb +8
- docudesk main: gh +1, cb +0 (clean fast-forward — safe to sync if needed)
- nextcloud-vue main: gh +0, cb +8 (cb is strictly ahead)

The cb +8 pattern across multiple repos suggests a coordinated post-migration release wave done directly on Codeberg.

**All 5 production beta branches:** in parity ✓ (auto-sync covers beta).

## Operational gotchas

1. **`git ls-remote URL <name>` is a prefix match, not exact** — `git ls-remote URL development` returns BOTH `refs/heads/development` AND `refs/heads/backup/development`. Bit me in the apply-phase parity check (false positive of parity because backup/development matched the same SHA on both platforms). Always use `git ls-remote URL refs/heads/<name>` for exact-match parity scripts.
2. **`gh` CLI does NOT work with Codeberg** — Codeberg uses Gitea/Forgejo API, not GitHub. Use raw `curl` + PAT or the `tea` CLI (not installed). All my admin-merges, PR creates, etc. happen on the github.com side. Codeberg is a content mirror, not a separate workflow surface.
3. **Codeberg refs ship with `backup/` prefixes** — agents that grep for the security fix commit may find it on a backup ref but not `development`. Verify the file content (not just the commit SHA) when testing post-migration parity.

## Apps NOT migrated (will stay on GitHub indefinitely or migrate later)

- **apps-extra meta-repo** (LarpingNextApp on GitHub) — filter-repo'd to strip Jira token, pushed to `wip-pre-codeberg/2026-05-28` backup branch on github.com/ConductionNL/LarpingNextApp. NOT on Codeberg. If/when migrating, push the sanitized history; do not blindly mirror local because of remaining secrets in OTHER local-only branches.
- **concurrentie-analyse / market-intelligence** — GitHub LFS budget exceeded; cannot push there. Codeberg LFS support / quota is the migration unblocker.

## Wave-9 apply (the actual changes pushed)

- `nextcloud-vue` development: `fe46468 → 1840210` (today's wave-7 XSS fix)
- `hrmq` development: `53add1e → c72eb39` (Codeberg banner)

That's it. The rest was auto-synced by `codeberg_sync.py` before I arrived.

## Test verification (cloned fresh from Codeberg, post-apply)

- `git clone https://codeberg.org/Conduction/openregister.git` works anonymously
- Wave-9 critical fix materially present:
  - `lib/Service/Object/RevertHandler.php:146-151` (PermissionHandler::hasPermission + NotAuthorizedException)
  - `lib/Db/MagicMapper.php:3099` (`unset($metadata['owner'], $metadata['authorization'])`)
  - `lib/Service/Object/SaveObject.php:3481` (`applyOwnerAttribution` as sole owner setter)
  - Commit `30e697e19` (#2008) in history
- `php -l` clean on all 3 files

## Open follow-ups

- Production main branches: coordinate gh↔cb reconciliation when next stable release cuts
- hydra dev cb-authoritative: future fix waves need to PR against Codeberg, not GitHub, for community-sync work
- apps-extra meta-repo: consider Codeberg migration once secret-scanning blockers are fully resolved (Jira token rotated 2026-05-29; user-side branches may still hold secret in local-only refs)
