---
name: a-quarantine-directory-relies-on-the-discovery-rule-you-are-changing
description: "I made the Newman runner recurse to close a coverage gap, and it executed buildiq's deliberately quarantined collection, whose README documented the non-recursion I removed."
metadata:
  node_type: memory
  type: reference
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T13:00:36.909Z
  hub: hub_release-and-branch-protection
  visibility: public
---

`.github` #702 changed the Newman runner from globbing one flat directory to
`find . -name '*.postman_collection.json'`, to close the gap where the validate
step counted recursively and the runner ran only the top level.

⚠️ **It executed `buildiq/tests/integration/quarantine/`, and that directory's
README documents the exact behaviour I removed:**

> CI runs `*.postman_collection.json` in `tests/integration/` **non-recursively**
> so nothing in this directory is executed.

🔑 **The quarantine was not neglect, and the README says so:** the collection
asserts the `{fromRef}/{toRef}` grammar REQ-OBV-005 specifies and
`ApplicationsController::resolveVersionBlob()` does not implement. *"Rewriting
it to match today's behaviour would convert a product gap into a fixed-looking
test."* So at the collection level the only two fixes were **delete the
evidence or fake it**. When both available fixes are bad, the runner is wrong.

**Worse, I had already seen the directory.** My own #702 comment names it:
*"buildiq's sit in `tests/integration/quarantine/` ... Recursing here is what
closes that class."* I found the files, counted them, and never opened the
README sitting beside them.

✅ **The fix: the runner honours the SAME marker the gate reads** —
`@newman exclude <reason>` in `info.description` (gate-112's marker). One
declaration, honoured in both places. Before, the marker told the gate not to
report a collection while the runner ran it anyway: the finding is silenced AND
the job is red. A **bare** marker does not skip, or "write nothing" becomes the
cheapest way to delete a test. `.github` #714 + buildiq #727.

**Two transferable rules:**

1. **Before changing a discovery rule, read what the discovered thing says
   about itself.** A `README.md` next to the files is part of the contract.
2. **Measure the blast radius of a discovery change by re-running the NEW rule
   over every caller.** One script over the 21 repos, reading each caller's
   `newman-collection-path`, found buildiq is the only app with a nested
   collection. That is a 30-second answer to "who does this break".

Related: [[a-gate-finding-is-a-question-not-an-instruction]] is the same shape
one level up. [[a-new-gate-ships-as-a-warning-first]] is what I should also
have done here: a discovery widening is a behaviour change, and it landed
blocking.
