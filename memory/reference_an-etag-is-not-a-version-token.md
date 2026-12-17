---
name: an-etag-is-not-a-version-token
description: A write inside one mtime tick need not move a Nextcloud etag, so an optimistic-lock guard built on getEtag() compares equal on a changed document and is inert.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **AN ETAG IS NOT A VERSION TOKEN.** filinq's `GuardedWriter` compared the
caller's version against `$file->getEtag()` immediately before writing. CI on
2026-09-07 caught that comparison finding two different documents equal:

```
read   -> version e6748d599be5c05c06532bf4588bfc31
edit   -> accepted, answers with the SAME version
read   -> "With kind regards," is there, version STILL e6748d59…
edit   -> presents the ORIGINAL version, accepted,
          "SHOULD NEVER LAND" lands on top of the intervening write
```

Nextcloud's etag is a **cache-validity token derived from the storage's
metadata**. A write that lands inside one mtime tick does not have to move it,
and on that storage it did not. The guard was not weak, it was **inert**:
whether an agent could clobber a concurrent human edit turned on which second
the two writes fell in. That is why it had been green for weeks.

🔑 **Version by a hash of the bytes.** Two packages that hash the same ARE the
same bytes, so a token that still matches means nothing was overwritten, which
is exactly what the caller is asserting. Prefix it (`sha256:…`) so a stale
client's etag fails to match and is refused with "read it again" rather than
compared.

🔑 **`putContent()` does not refresh the in-memory FileInfo.** Re-reading the
etag from the node after a write hands the caller a token for the document it
just replaced. Answer with the version of the bytes you wrote.

⚠️ **THE UNIT TESTS WERE GREEN THROUGHOUT**, because each fed the comparison two
literally different strings and asserted it refused. That is a test of `!==`,
not of the property. A test that can catch this sets the double's etag to the
very token the caller presents while the CONTENT differs. See
[[a-test-that-feeds-two-different-literals-tests-not-equals]].

Fixed in ConductionNL/filinq#1039.
