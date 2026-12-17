---
name: a-queued-pages-deploy-republishes-an-older-tree
description: "A green GitHub Pages deploy can serve a stale page for one path: Fastly holds the old object and query-string cache-busting does not work on Pages. Diagnose with the `age` header and a control file, not by re-deploying."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-23T22:19:40.228Z
  hub: ops-incidents
  visibility: public
---

Observed 2026-08-23/24 on `design-system` / identity.conduction.nl. Kept because
I got the diagnosis wrong twice before getting it right, and both wrong turns are
easy to repeat.

## The symptom

`design-system#51` merged to `main`. The `pages.yml` run went green. The
published page still showed the old content **over an hour later**, and I
reported it as live.

## The actual cause

**A stale Fastly cache object on that one path.** The deploy was correct
throughout.

The decisive measurement is the `age` header compared against a **control file**
from the same deploy:

```
identity/voice.html        age: 1004
identity/foundation.html   age: 55
```

Same deployment, same directory. One path was pinned in a ~17-minute-old cache
object while its neighbour was fresh.

Confirming the deploy was fine, not the site:

```bash
# 1. the artifact actually contains the change
gh api repos/<o>/<r>/actions/runs/<id>/artifacts -q '.artifacts[0].id'
gh api repos/<o>/<r>/actions/artifacts/<aid>/zip > a.zip   # unzip -> artifact.tar -> untar
# 2. control files match served bytes exactly
#    identity/index.html      artifact=12208  served=12208
#    identity/foundation.html artifact=14830  served=14830
#    identity/voice.html      artifact=34805  served=24795   <-- only this one
```

⚠️ **Query-string cache-busting does NOT work on GitHub Pages.** `?cb=123`
returns the same cached object (and a bare `?x=` on a `.html` can 301). There is
no supported purge; the fix is to wait out the TTL or change the file so the
object key changes.

## Two wrong turns I took first

**1. "A re-run republished an older tree."** I sliced `updatedAt` to `[11:19]`,
which drops the **date**, and read runs from **Aug 18 and 21** as having finished
after mine on Aug 23. 🔑 **Never slice a timestamp to time-of-day when ordering
events.** Sort on the full ISO string.

**2. "The origin is serving old content."** The served bytes (24795) matched
**neither** `main` (34805) **nor** its parent (27872). A served artefact that
matches no commit in the branch is a **cache** signature, not a bad deploy. If it
had been a rollback it would have matched some real commit exactly.

## What to actually do

1. Verify the deploy against **served bytes**, never the green tick. That part of
   my instinct was right and is worth keeping. See
   [[a-check-that-reads-the-source-cannot-see-the-artifact]].
2. Before concluding the deploy is broken: check `age`, and check a **control
   file** from the same deploy. If controls match, the deploy shipped.
3. Compare the served size against every candidate commit. Matching none means
   cache.
4. Only then consider re-dispatching. I dispatched twice for nothing.

⚠️ `identity.conduction.nl/identity/voice.html` 307-redirects to
`/identity/voice` at the Cloudflare layer. `WebFetch` follows it silently, so a
check written against the `.html` URL is not testing the URL it names.

Related: [[ci-instruments-that-lie]], [[hub_ci-lies]],
[[the-instrument-reported-success-four-times]].
