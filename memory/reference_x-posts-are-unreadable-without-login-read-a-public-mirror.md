---
name: x-posts-are-unreadable-without-login-read-a-public-mirror
description: "Fetching an x.com status URL returns no post content because X requires login; read the post through a public mirror and treat linked articles as possibly promotional"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: a754bd16-2dbe-4179-9f48-df8be1d4901c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

2026-10-16: Ruben asked to mirror the memory setup on an X post (x.com/ch3nweiii/status/...). Fetching the x.com URL directly gave no post content because X serves nothing without a login. The post was read via a public mirror of the same status URL instead (the session did not record which mirror).

The "underlying article" turned out to be another account's paid reverse-engineering course plus a product pitch; only the seven-step agent setup in the post itself was useful.

**How to apply:** when Ruben links an X post, go straight to a public mirror instead of retrying x.com, and separate the actual technique from any course or product pitch before comparing it with our setup.
