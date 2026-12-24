---
name: a-catch-around-a-fail-fast-helper-hides-a-renamed-label
description: navTo throws BY NAME when a sidebar label is gone; three specs wrapped it in .catch(() => {}) and ran against the Dashboard instead, green, for as long as the rename stood.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

dossiq's `navTo(page, label)` resolves a sidebar label to its href and throws a
NAMED error listing the available labels when nothing matches — written that way
deliberately, because the previous version "swallowed this into two full-length
action timeouts and then silently asserted against the Dashboard".

Three specs then did this:

```ts
await navTo(page, 'Cases').catch(() => {})
```

`#1646` renamed `Cases` → `All issues`. Four specs that called `navTo` plainly
went RED and were fixed. These three went **green**, running every assertion
against whatever the Dashboard happens to render.

🔑 **A `.catch(() => {})` around a navigation or setup helper converts "I am on
the wrong page" into "I am on some page", and every assertion after it is
meaningless.** Grep for it whenever a label, route or selector is renamed:

```bash
grep -rn "navTo(.*)\.catch\|goto(.*)\.catch\|\.catch(() => {})" tests/e2e --include=*.ts
```

⚠️ **The loud failures are the cheap ones.** The rename broke 7 specs visibly and
3 invisibly; only the 7 were ever reported. When you fix a rename, count the call
sites and make sure the number that CHANGED matches the number that FAILED.

🔑 **Fix the class, not the labels:** make the helper accept a `RegExp` so a call
site can match both locales and survive a rename that keeps the meaning. A pinned
exact label breaks every call site simultaneously.

Same family as [[an-e2e-fixture-that-cannot-clean-up-breaks-its-neighbours]] and
[[moving-off-hash-routing-silently-hollows-the-e2e-suite]] — the suite runs, and
asserts against the wrong surface.
