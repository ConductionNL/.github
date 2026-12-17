---
name: an-ignored-query-parameter-truncates-silently
description: Two different APIs silently ignored a query parameter — the App Store's ?filter= and GitHub's advisory ?page= — one costing 31.7MB per lookup, the other truncating a corpus to its first page.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

# AN IGNORED QUERY PARAMETER IS A SILENT TRUNCATION (OR A SILENT 31.7 MB)

Hit twice in one day, in two unrelated APIs. Both returned **200 OK** with a
plausible body, so nothing anywhere reported that the parameter had no effect.

## 1. `?filter=` — the Nextcloud App Store

```
GET garm3.nextcloud.com/api/v1/apps.json?filter=notes
->  200, 755 entries, 31,701,904 bytes
```

The filter is ignored: a lookup for ONE app downloads EVERY app. `app-versions`
then kept the requested entry and discarded 754, so an advisory sweep over 88
enabled apps re-downloaded 31.7 MB per app — and twice per app, because
`listAdvisories()` and `listVersions()` each resolve a payload.

That is the real cost behind the endpoint that could not return at all: not
"176 external calls", but **176 calls each pulling a ~31.7 MB body**. Fixed by
caching every entry the response already contains (app-versions #167).

## 2. `?page=` — GitHub repository security advisories

```
GET repos/nextcloud/security-advisories/security-advisories?per_page=100&page=1
GET …&page=2      ->  byte-identical body
```

`page` is ignored; the endpoint paginates by an opaque cursor in the `Link`
header (`rel="next"` with `after=`). A page-number loop reads the first 100
records over and over.

I built a corpus with a page loop, deduplicated it to 100 advisories, and
described that as "the feed". Following the cursor reaches **277**. The number
I reported was real; the coverage behind it was not what I said.

## 🔑 The check

**Change the parameter and assert the response CHANGES.** One request proves
nothing:

```
a=$(curl -s "…?page=1" | sha256sum)
b=$(curl -s "…?page=2" | sha256sum)
[ "$a" = "$b" ] && echo "PAGE IS IGNORED"
```

For a filter: request a filtered value and assert the response contains ONLY
it, not merely that it contains it.

⚠️ **A parameter that is ignored looks exactly like one that worked**, because
the requested item IS in the response — alongside everything else. This is
[[a-check-that-did-not-run-looks-exactly-like-one-that-passed]] in the request
layer: the answer is present, so nothing feels wrong.

Related: [[the-app-store-publishes-no-security-advisories]] (where both of
these were found).
