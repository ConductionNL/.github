---
name: a-check-whose-page-is-too-small-blames-the-import
description: "A verification step that lists entities with a fixed _limit reports \"missing after import\" when the instance simply has more rows than the page holds."
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-08-30T21:20:27.479Z
  hub: hub_ci-probe-design
  visibility: public
---

`decidiq/tests/e2e/ci-seed.sh` verified its register import by fetching
`/apps/openregister/api/schemas?_limit=1000` and reporting every required slug
it could not find:

```
::error::Decidiq schemas missing after import:
  ['meeting', 'action-item', 'minutes', 'vote', 'transcript', ...]
::error::The e2e suite cannot address meetings, decisions, agendas or voting
         rounds without them
```

**All ten were in the database.** Measured 2026-08-30: the shared dev instance
has 35 apps installed and **1111 schemas**, so ten decidiq rows fell off the end
of a 1000-row page. The import had worked perfectly.

**Why this is worse than a plain wrong answer.** The message names a plausible
cause and sends you to investigate the import: the repair step, RBAC, the
version gate, the fragment merge. All of it healthy. Nothing in the error hints
that the QUESTION was too small.

🔑 **Two rules for any list-then-assert check:**

1. Size the page past any plausible instance, not past the one you tested on.
   CI installs 2 apps; a developer's box has 35.
2. **Detect truncation instead of assuming it away.** If the response comes back
   exactly full, the page is the suspect — say so, and never let that path emit
   a "missing X" finding.

```bash
if [ "${COUNT}" -ge "${LIMIT}" ]; then
    echo "::error::listing came back exactly full (${COUNT} of _limit=${LIMIT}) — TRUNCATED"
    exit 1
fi
```

Same family as [[would-the-instrument-say-the-same-thing-if-it-were-broken]] and
[[grep-for-a-setting-matched-the-comment-about-it]]: the instrument ran, printed
a confident finding, and was measuring its own limits.

Fixed in decidiq PR #1024.
