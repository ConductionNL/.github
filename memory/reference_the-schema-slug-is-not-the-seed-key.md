---
name: the-schema-slug-is-not-the-seed-key
description: A register seed's schema KEY is often not the registered slug; a declarative widget naming the key renders an empty card with no error.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

In `lib/Settings/<app>_register.json` the `components.schemas` **key** is not
necessarily the slug the schema is registered under. The authority is
`schemas[key].slug`. Measured across the ADR-114 Reports rollout:

| app | key | actual slug |
|---|---|---|
| larpinq | `event`, `skill`, `item` | `larping_event`, `larping_skill`, `larping_item` |
| decidiq | `Decision`, `VotingRound` | `decision`, `voting-round` (all kebab) |
| buildiq | `Application`, `exportJob` | `built-app`, `export-job` … but `ApplicationVersion` stays **`applicationVersion`** |
| filinq, planninq, opencatalogi, humaniq | — | key == slug, no overrides |

**buildiq is the nastiest**: three of four are kebab-case, so spotting the
"pattern" and tidying the fourth into `application-version` breaks it.

Why slugs get prefixed: slugs are **global on a shared OpenRegister**, so
larpinq renamed `skill` to `larping_skill` because pipelinq also ships a
`skill`. See [[a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema]].

**Why it bites silently.** A declarative `type: dashboard` widget
(`stat`/`chart`/`object-table`) whose `source.schema` names a slug nothing
answers to renders its card, its title, and **no value** — no console error, no
empty state. gate-107 and the l10n gates all pass.

🔑 Read the slug, never the key:
`python3 -c "import json;print({k:(v.get('slug') or k) for k,v in json.load(open(SEED))['components']['schemas'].items()})"`

⚠️ **Read the real seed, not the mock.** humaniq's `humaniq_register.json` has
**zero** schemas (they live in `lib/Settings/register.d/*.json`) while
`humaniq_mock_register.json` has all 54 — and a mock import duplicates every
slug ([[a-mock-register-import-duplicates-every-schema-slug]]).

The e2e guard that catches it: assert the page contains **a digit**
(`toContainText(/\d/)`), not that the card exists.
