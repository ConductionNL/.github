---
name: nextcloud-tables-gets-federated-stores-after-buildiq-parity
description: "Ruben, 1 Dec 2026: once buildiq's features are done in Nextcloud Tables, Tables must support federated stores: find, install and publish apps through GitHub, GitLab and Forgejo, plus the same mechanism for stores inside apps"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 2e9417a0-6a44-460f-828f-2d4cab7f3ae5.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

Full note with Ruben's answers: `/home/rubenlinde/tables-lanes/RUBEN-2026-12-01-federated-stores.md`. Read it before designing. The requirement starts after buildiq's features are finished in Tables.

- **App store:** find, download and publish apps through GitHub, GitLab and Forgejo instances.
- **Same mechanism, abstract:** an app built in Tables can run its own store, for example case types for a case management app. The app declares what an item is and what installing it writes.
- **The code hubs are the stores.** There is no separate store database; a store inside an app is a filtered view of the hubs. The manifest declares hub sources, an admin may add more.
- **Identification:** a repository with a `publiccode.yml`, for apps and for configurations. No fixed list of organisations.
- **Scope:** it installs configurations and Tables apps, never Nextcloud apps; those stay in the Nextcloud App Store.
- Related ADRs, under review on 1 Dec: ADR-129 (hydra#805, store plane) and ADR-126 (hydra#800, Store entry in the Advanced foldout).

**Open conflict:** the note proposes an `x-conduction` block in `publiccode.yml`, but the reference parser rejects unknown keys. See [[publiccode-yml-has-no-extension-keys]]. Check what ADR-129 says now before building on it.

**Why:** Ruben wants Tables to get its own app ecosystem on open code hubs.
**How to apply:** take this up in the buildiq-to-Tables project, after parity. On 1 Dec it was passed around by cross-session message; the session this was harvested from did not own the project and did not pick it up, so check whether another one did.

Related: a private note [[forgejo-publiccode-issue]] [[federated-config-sharing]]

**Picked up and conflict ruled on (1 Dec 2026).** The Tables session (`apps-extra-5b`) took it as milestone M6 in the Tables plan (plan files 06 and 09, Q10/Q11). On the "open conflict" above Ruben decided: propose the fields upstream to the publiccode.yml standard first, and keep `x-conduction` (`app`, `kind`, `schemas`) until they are accepted, knowing our files fail the strict validator. ADR-129 (hydra#805, in review on 14 Dec) says so. Every item repository also carries the topic `publiccode`, the fallback where code search is unavailable.
**Hub limits:** GitHub code search needs a token, 10 requests a minute, at most 1,000 results, default branch only, files under 384 KB. GitLab cross-project code search needs advanced search (Premium or Ultimate) or exact code search, else `GET /projects?topic=publiccode`. Forgejo's `REPO_INDEXER_ENABLED` is off by default. So cache, show a trust signal and give the admin an owner filter.
