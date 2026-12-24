---
name: compdiff-blocks-webdav-reads-unless-the-spec-allows-them
description: "compdiff (design-system scripts/screens/compdiff) blocks every non-read request, so Nextcloud Files, Calendar and Contacts pages render an error ('Deze bewerking is niet toegestaan') unless the spec row passes --read-methods PROPFIND|REPORT|SEARCH"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-measurement-errors
  visibility: public
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-18T00:02:33.338Z
---

17 Dec 2026. `./demo measure officeeu <design-system>` (workspace-demo `.github/compdiff/measure.sh` -> design-system `scripts/screens/compdiff/compdiff.mjs`) captured both Office EU Files boards as Nextcloud's error state "Deze bewerking is niet toegestaan" with "Opnieuw proberen", and reported 13-16 "missing on live" components. The same URLs in a plain Playwright login showed the folder's 10 rows and no failed request.

**Cause:** compdiff routes every request and lets only GET, HEAD and OPTIONS through (plus `/login` and explicitly allowed reads), so a measurement can never change the demo. Nextcloud Files lists a folder with a WebDAV `PROPFIND`; Calendar and Contacts use `REPORT`/`PROPFIND` (CalDAV/CardDAV). Blocked, the app shows its error page, and the comparison measures that.

**Fix:** the spec row passes `--read-methods PROPFIND|REPORT|SEARCH` (live.mjs `DAV_READ_METHODS`; only under `/remote.php/dav/`, writes stay blocked). workspace-demo#340 did it for the officeeu Files rows.

**How to apply:** any compdiff row for a page that lists files, calendars or contacts needs `--read-methods`. When a live capture shows an app error that a normal browser does not, suspect the harness first: compare with a plain Playwright login on the same URL before calling it a product bug. Related: [[the-instrument-answers-about-something-adjacent]].
