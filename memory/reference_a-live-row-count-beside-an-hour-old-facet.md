---
name: a-live-row-count-beside-an-hour-old-facet
description: "A live row count beside an hour-old facet"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---
# A live row count beside an hour-old facet

2026-09-09, dossiq. The last red in a 381-test e2e suite. Three sessions had
already diagnosed it as a page-versus-facet bug in `@conduction/nextcloud-vue`,
the library fix (#1036, `ff8efa6f8`) shipped in 2.42.0, dossiq took it, and the
test still failed.

## What it was

`OCA\OpenRegister\Service\Object\FacetHandler::getFacetsForObjects()` caches the
whole facet response for **3600 seconds** in the `openregister_facets` memcache.
The key is the query, the facet config, the user and the organisation. **No object
write invalidates it.** Only a schema change and the admin action at
`DELETE /api/settings/cache?type=facet` clear it.

So one response carries a **live** `results`/`total` and a **stale** `facets`
block, and nothing in the payload says the two disagree.

## The measurement that settles it in ten seconds

Same endpoint, same instant, one extra parameter so the cache key misses:

```
GET .../objects/dossiq/caseType?_limit=1&_page=1&_facets=extend
    total 25   buckets ['E2EZAAK-… Vergunningen']            <- cached
GET .../objects/dossiq/caseType?_limit=1&_page=1&_facets=extend&_order[title]=asc
    total 25   buckets ['E2EZAAK-… Vergunningen','ZZTEMP …'] <- fresh
```

🔑 **An added `_order` is a free cache-buster.** If two otherwise identical
requests disagree, you are looking at the cache, not the data.

## Why it looked like a broken feature

`CnFolderSidebar` builds the folder pane of an index page from that facet. On CI,
one Playwright worker opened the page, warmed the facet, and deleted its rows in
teardown. The retry worker seeded its own category, opened the same page inside
the hour, and was handed **the dead category and not its own**. The failure
screenshot read `Showing 20 of 27`: rows live, facet three minutes old.

🔑 **READ THE SCREENSHOT, NOT THE TIMEOUT.** The pane was not empty. It drew one
folder, for a prefix belonging to a different worker process. "No folder" and
"the wrong folder" are the same 15-second timeout and completely different bugs.

## The traps this dodged

- **Three sessions blamed the library, then blamed it again after the fix landed.**
  Proving both consumer halves correct FIRST is what localised it: `facetable:
  true` on the property, `_facets=extend` auto-sent by the store, and a browser
  run showing the pane drawing a folder for a category with no row on page one.
- **A docblock outlived its truth.** dossiq's manifest note said `field` "derives
  the folders from the distinct values of the rows themselves". True until #1036,
  false after, and it sent readers back to the page-size theory every time.
- **Do not clear the cache from the test.** `DELETE /api/settings/cache?type=facet`
  is an admin action a page reader cannot take. A test that arranges a state no
  user can reach asserts the arrangement.

## Filed

ConductionNL/openregister#3560 (cache the facet, but put a per-(register, schema)
freshness token in the key). Parked consumer-side in ConductionNL/dossiq#2278 with
`test.fixme`; deleting one line unparks it.

**The rule.** A count may lag. A bucket list may not, because a bucket list is
offered to the reader as a place to go.


## A FOURTH session walked into it, hours later, and the twist is worth adding

2026-09-09, later the same day. I re-derived the whole page-size theory from
dossiq's `_folderSidebarNote`, checked three narrowing levers, found none, and
shipped a `test.fixme` plus an issue (dossiq#2204) asserting the wrong cause.
Both had to be withdrawn.

🔑 **The sharp version of "a docblock outlived its truth": I HAD PUBLISHED THE
RELEASE THAT MADE IT FALSE, ninety minutes earlier.** I promoted nextcloud-vue
beta into main and published 2.42.0 for the `CnDetailPage` refresh fix. #1036
rode along in the same 110-file promotion and changed how `field` resolves
folders. Then I read a host-repo note about that library and treated it as
current.

🔑 **So after ANY dependency bump, the host repo's prose about that dependency is
the least trustworthy thing in the tree.** Code gets tested against the new
version; comments do not. Grep the notes that name the package you just moved,
before reasoning from any of them.

🔑 **And the `_order` cache-buster is an API-request parameter, not a route one.**
I tried it on the browser URL, where `CnIndexPage` writes `_order` and never
reads it back, so the navigation changed nothing and looked like it disproved the
theory.
