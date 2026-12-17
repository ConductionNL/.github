---
name: store-over-federated-config
description: "OpenRegister had two stores; the one users can see exchanges rows, the one that exchanges schemas and flows had no UI."
metadata:
  node_type: memory
  type: project
  originSessionId: c63f71ff-7620-4d21-9497-b3d33f5e4d6d
  modified: 2026-09-03T20:04:20.268Z
  hub: hub_programmes
  visibility: public
---

Started 2026-09-03. Ruben asked whether the store is "actually doing what it
should". It is not.

**Two stores, neither aware of the other.** Verified: nothing under
`lib/AppHost/` referenced `ShareableConfigTypeRegistry`, `FederatedConfigService`
or `IShareableConfigType`, and the `apphost-store-plane` spec never mentions
federated config, shareable markers or config sets.

| | `apphost-store-plane` (ADR-080) | `federated-config-sharing` |
| --- | --- | --- |
| status | spec `done`, install merged in or#3365 | 21/25 tasks, backend built, **no UI** |
| travels | rows of ONE allowlisted schema | registers, schemas, objects, views, **flows**, sources, mappings |
| shareability | the consuming app's manifest allowlist | **the schema itself**, `x-openregister-shareable` → `SchemaShareableConfigScanner` |
| trust | bearer token to one registry | Ed25519 signed bundles, per-org RBAC, credential broker |

The second is what Ruben means by a store, and **its own spec calls it that**:
"A schema SHALL be able to opt its objects into the store with a single marker."
`ConfigSetShareableConfigType` = "an app's worth of configuration at once".
Type ids: `openregister.configset`, `openregister.flows`,
`openregister.registers`.

**A store item is a collection of schemas + flows providing a functionality**:
a default gemeente (decidiq), case types (dossiq), forms (portaliq), whole apps
(buildiq), tax schemas (humaniq), administration setups (shillinq).

🔑 **The first catalogue is already written: each app's SEED DATASETS.** decidiq
ships four in `lib/Settings/profiles/` (municipality, association/VvE, company
board, works council), imported by `SeedProfileService`. They are configuration
sets with a different file extension.

**Two decisions taken, both stated for veto in the PRs.**
1. **A conventional bundle path.** `discover()` returns REPOSITORIES and
   `publish()` takes a caller-supplied path, so a browsed card had no path and
   could never be installed. Convention: `openregister.json`, then
   `.openregister/config.json`.
2. **No schema allowlist on a configuration install.** A set exists to introduce
   schemas the instance does not have yet, so `installable` would refuse exactly
   the sets worth installing. The trust boundary is the PUBLISHER
   (`isSourceAllowed()` + trusted keys). I first wrote the spec the other way and
   corrected it in its own commit.

**Shipped.** openregister#3386 (engine + openspec change), nextcloud-vue#976
(manifest `types`, card shows type + publisher, released via development → beta
→ main), decidiq#1123 (draft: store block + 4 seed sets as builtIn + menu 92).

⚠️ **nc-vue releases: `main` publishes `latest`, `beta` publishes the prerelease,
via semantic-release on push.** development → beta → main ran EIGHT times on
2026-09-03. **Verify a release by UNPACKING it** — 2.35.5 existed while still
lacking the change. See [[app-chrome-seven-items]].
