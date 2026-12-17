---
name: json-load-hides-duplicate-keys
description: "Python's json.load silently keeps the LAST of a duplicated key, so every assertion made through it passes while the file is malformed — a bulk edit inserting a key some objects already have is invisible"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T18:54:36.956Z
  hub: hub_ci-probe-design
  visibility: public
---

A `replace_all` that swaps one JSON key for another **inserts a duplicate**
wherever the target object already had the new key. `json.load()` accepts that
without a word and keeps the LAST occurrence.

Measured 2026-08-15 on hermiq: replacing every
`x-openregister: {publicRead…}` with an `authorization` block gave the `Agent`
schema — which already declared `authorization` after its `properties` — two
copies. Then:

```
  total schemas: 29   without a read rule: none      <- my check, via json.load
  /components/schemas/Agent: DUPLICATE KEY "authorization"   <- CI, strict parse
```

🔴🔥🔥 **Every assertion I ran passed while the file was malformed.** The count
was right, the shape was right, the rule was present. The file was still wrong,
and two CI jobs failed on it (`check:specs` and `Spec Validation`, both of which
run the strict parse first).

🔑 **Verify a bulk JSON edit with a duplicate-detecting parser:**

```python
import json, collections
def hook(pairs):
    c = collections.Counter(k for k, _ in pairs)
    dupes = [k for k, n in c.items() if n > 1]
    if dupes: print('DUPLICATE KEYS:', dupes)
    return dict(pairs)
json.load(open(path), object_pairs_hook=hook)
```

⚠️ **The blast radius is "objects that already had the key"** — so the safe
pre-check before any bulk key swap is: how many targets ALREADY declare the
destination key? hermiq had exactly 1 of 29, which is why it was easy to miss
and why the other repos in the same sweep (petstore 0/3, spectr 0/37, template
0/1) were unaffected.

✅ Several apps ship `tests/validate-json-strict.js`, which does exactly this.
Run it — it is the tool's own command, and it names the schema.

Related: [[verification-instruments-that-truncate]] ·
[[always-fix-preexisting]].
