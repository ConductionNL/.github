---
name: a-constant-bundle-cache-buster-lets-a-long-lived-browser-mix-chunks
description: "dossiq serves every bundle as ?v=<fixed hash>, so a long-lived browser tab can load a fresh entry chunk with a cached older chunk after a rebuild and throw 'Cannot read properties of undefined (reading 'call')' or render an empty admin page."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

18 Oct 2026. BLD-Dq-I saw an empty `#dossiq-settings` and a webpack `reading 'call'` TypeError on its own long-lived browser-N connection while LIVE rebuilt the mount; a fresh headless context with CDP `Network.setCacheDisabled(true)` rendered the page fine (381k chars of HTML, all requests 200). LIVE's screens-diff always uses a fresh Chrome per board with cache disabled, so its shots were not affected.
**Why:** the `?v=` query (e.g. `3bfcd876-15`) does not change across rebuilds that keep the app version, so chunks from two builds mix.
**How to apply:** after any rebuild of the mount, hard-reload or use a fresh context before drawing conclusions from a persistent browser connection. Real users can hit the same after an upgrade that keeps the version; hashed filenames or a version bump per build would close it.

Related: [[a-measuring-stub-can-be-the-bug-you-chase]]
