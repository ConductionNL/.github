---
name: a-parallel-refactor-of-the-call-site-drops-your-new-constructor-argument
description: Git merged a new ctor param and a parallel extract-method of its only call site cleanly, leaving development unable to construct the class at all
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

Adding a constructor argument AND another session extracting that
constructor's only call site into a helper merge **without a conflict**, and
the result cannot be constructed. Observed 2026-09-04 on openregister: PR #3395
added `GitHubStoreSource $gitHubSource` to `GenericStoreController`, while
`bbd743ee9` extracted the inline `aliasControllerUnlessLeafDefinesIt(...)` block
into `Bootstrap::aliasStoreController()`. Git took the new parameter from one
side and the new call site from the other. `development` then had a controller
requiring 11 arguments and a factory passing 10 — **every store request would
fatal at dispatch**.

**Why nothing caught it.** Both halves are individually correct and both
branches were green. The call is `new $class(...)` through a class-name
*string* constant, so psalm, phpstan and phpcs all see nothing. The unit tests
construct the controller directly rather than through the container. Admin
merge makes this likelier, not less: the interaction only exists after both
land, which is precisely what CI never builds.

🔑 **After merging a stacked PR, re-read the merge result of the file you
changed — not your branch's version of it.** `git show
origin/development:<file>` and count the arguments against the constructor.

🔑 A DI wiring check that resolves every class-name constant to a file catches
the sibling defect (a constant naming a class that does not exist) and is worth
keeping; it found that `STORE_ACTION_AUTHORIZER` did not yet exist on the
branch I had just added it to. Resolve by FILE, not `class_exists()`: autoload
pulls in `OCP\AppFramework` and fatals outside a Nextcloud runtime.

⚠️ My first version of that check reported all 24 constants missing, because
single-quoted PHP writes `'A\\B'` and the regex captured both backslashes.
Everything failing at once is the tell that the checker is wrong, not the code.

Related: [[read-the-exit-code-not-the-summary-line]],
[[check-for-a-parallel-fix-before-building-one]].
