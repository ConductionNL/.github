---
name: the-demo-data-e2e-never-made-the-choice-it-asserted
description: an e2e posted the load action and asserted a non-zero import count without ever choosing a dataset, so it measured the CI seed instead of the app
metadata:
  type: project
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

`installing the demo data reports HOW MUCH landed` posted
`POST /api/setup/action/install-demo-data` and asserted the message names a
non-zero object count. It never said **which** dataset.

Fine while the step had one outcome. Once the step became a choice and the CI
seed recorded `demo_dataset = none`, the load correctly imported nothing:

    Error: the install message must name a non-zero object count;
    got: "No example data was loaded."

🔑 **A test has to arrange the precondition it asserts against.** It picks the
shipped dataset first now, reading the id from `GET /api/setup/status` rather
than writing `'demo'` as a literal — the choice step declares
`optionsSource: datasets` and carries no options of its own, so that response
IS the list an operator sees, and a hardcoded id passes while the cards render
empty.

⚠️ **filinq was worse and looked fine.** Its `api()` helper took no body and
silently sent none, so a test asserting a 400 rejection got 200 — and its
sibling `choosing none closes both steps` PASSED throughout, for the wrong
reason: the seed had already stored `none`, so an assertion about a POST that
never carried a body read as a decision the test had made.

12 apps, one PR each. Related:
[[a-seed-that-writes-one-key-of-two-reopens-the-wizard]].
