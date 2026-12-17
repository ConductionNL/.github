---
name: a-config-key-no-component-reads-is-a-comment
description: "A manifest/config key that no component accepts as a prop renders NOTHING and errors NOTHING — 31 related-object lists across 20 shillinq fragments were dead because the key was `relatedLists` and the prop is `relatedCollections`"
metadata:
  node_type: memory
  type: reference
  originSessionId: 29f93596-af13-4f74-9c72-47b315316fa2
  modified: 2026-08-21T00:01:36.818Z
  hub: hub_platform
  visibility: public
---

# A config key that no component reads is not a feature — it is a comment (2026-08-21, shillinq)

`src/manifest.d/*.json` fragments declared related-object lists under
**`relatedLists`**. No `Cn*` page component accepts that prop —
`CnDetailPage`'s is **`relatedCollections`**. `CnPageRenderer` spreads
`config` onto props, so `relatedLists` landed in `$attrs` and rendered
**nothing**. No error, no warning, no console noise. The page just showed the
generic "No relations yet" widget.

**39 entries across 21 fragments were dead.** Every related list in the app.

🔑 **The root enabler: `src/manifest.d/*.json` fragments were UNVALIDATED
ENTIRELY.** The shell generator drops `config`, so nothing ever inspected page
configs. That is how one misspelling survived in 21 files across many months.
When a file type has no validator, spelling drift is unbounded.

## The token vocabulary was a second, independent dead layer

`resolveFilterTokens.js` knows exactly: `@objectId`, `@object.<field>`, `@me`,
`@now`, `@workspace.*`, `@config.*`.

⚠️ **`@self.id` and `@self.ruleCode` are NOT tokens.** They pass through
unresolved, and `hasUnresolvedTokens()` then makes the widget **skip the query
entirely**. 9 blocks were broken twice over — dead key *and* dead token.

- `@objectId` → the row's **UUID**.
- `@object.<field>` → a **flat payload field** only; it cannot reach
  `@self.slug`.

## The discipline that made the sweep safe

🔑 **A converted-but-wrong filter renders empty while LOOKING fixed** — worse
than an obviously dead key, because it removes the symptom that would have
prompted another look. 8 of the 39 entries were therefore **removed with a
written reason** rather than converted on a guess (`@self.slug` unreachable;
`templateOverrideSlug` stores a slug while templates expose only `name`;
`FluxService::persistRun()` saves no `fluxRunId` at all; an inverse
`foreignKey:"id"` lookup `relatedCollections` cannot express).

⚠️ **A schema `example` can be STALE.** market-government-separation's example
said `ca-mo-sp-014` while the seed actually stores `MO-SP-015`. Choose the
token from what the child **stores** — writer-proven, reader-proven, or
seed-proven — never from the example.

Gate added in `tests/validate-manifest.js`: hard-fails on dead config keys,
fails if it inspected zero fragments/configs, and re-derives real prop names
from the installed `Cn*` components (894 props / 250 components) so the
deny-list's premise cannot silently drift. The one pending fragment is
exempted by a **self-retiring** entry that FAILS once its fix lands — a waiver
that cannot outlive its reason.

Related: [[registered-is-not-reachable]], [[routable-is-not-reachable]],
[[a-flag-set-but-never-read-is-a-comment-not-a-guard]],
[[two-widget-registries-with-disjoint-vocabularies]].
