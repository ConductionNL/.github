---
name: a-change-claiming-to-be-the-last-of-its-kind-is-not-a-measurement
description: "decidiq's the-last-two-dutch-names said no Dutch-named schema was left; two active ones were, and their descriptions documented enum values an earlier change had already renamed"
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-09-05T14:36:12.513Z
  hub: hub_ci-probe-design
  visibility: public
---

`the-last-two-dutch-names` (decidiq #1179) states in its proposal: *"These are
the last two Dutch-named schemas in this app that are not Woo and DiWoo
publication plumbing"*, and its commit says *"After this, decidiq ships no
Dutch-named schema except the three Woo ones."*

Both were false when written. `OnboardingTraject` and `OffboardingTraject` were
active, and so were four Dutch routes.

**Nothing was lying; nobody had measured.** The claim was a summary of the work
in front of the author, not a sweep of the tree.

## The measurement that settles it

Merge the register the way the app does, then list ACTIVE slugs. Schemas live
under `components.schemas`, NOT a top-level `schemas` key, and a fragment
overlays a schema by KEY:

```python
base = json.load(open('lib/Settings/decidesk_register.json'))
merged = dict(base['components']['schemas'])
for f in sorted(glob.glob('lib/Settings/register.d/*.json')):
    for k, v in json.load(open(f))['components']['schemas'].items():
        merged[k] = {**merged.get(k, {}), **v} if isinstance(v, dict) else v
active = {(v.get('slug') or k) for k, v in merged.items()
          if v.get('x-openregister', {}).get('active', True)}
```

Reading a top-level `schemas` key returns **zero schemas and zero findings**,
which looks exactly like a clean tree. An answer of 0 is a bug until proven
otherwise. See [[a-wrong-measurement-is-worse-than-a-short-exemption-list]].

## The second finding, which is the more reusable one

🔴 **The prose beside a vocabulary drifts from it, and nothing checks.** Those
two schemas' `description` and `example` fields documented `gestart`,
`afgerond`, `verplicht` and `overgeslagen` — Dutch values an EARLIER change had
already anglicised to `started`, `completed`, `mandatory`, `skipped`. The enum
two lines above said one thing and the sentence describing it said another, for
months.

A value rename updates the `enum`, the migration and the stored rows. It does
not update the sentence next to them, and no gate, linter or test compares a
description to the enum it describes.

**So when you rename a value, grep the descriptions and examples for the OLD
value, not just the code.** And when you re-author a schema, read its prose
against its own enums before shipping it.

Related: [[openspec-task-checkboxes-are-not-evidence]] (a change's own bookkeeping is not
evidence of what it did), [[retiring-a-schema-has-six-places-to-follow-it]].
