---
name: the-dossiq-e2e-suite-refuses-to-run-against-8080
description: "dossiq's Playwright suite has NO default base URL on purpose: it seeds AND DELETES OpenRegister objects, so running it against the shared :8080 container corrupts other sessions' environments. The CI push run is the only safe gate."
metadata:
  node_type: memory
  type: reference
  originSessionId: c73df97d-c68f-41b8-aba4-2a7b1abbf00e
  modified: 2026-09-03T07:20:07.932Z
  hub: dev-environment
  visibility: public
---

**`tests/e2e/base-url.ts` refuses to guess.** Running the dossiq suite with no
`PLAYWRIGHT_BASE_URL` fails at config load with:

> No target Nextcloud configured. … There is deliberately no default: the
> historic one was http://localhost:8080, the SHARED development container,
> and this suite seeds AND DELETES OpenRegister objects — running it there
> corrupts other people's environments.

So the tempting move — "just run the e2e locally against 8080 before merging"
— is the one thing not to do. It is not slow or awkward, it is destructive to
whoever else is on the box.

🔑 **The authoritative e2e gate is the `development` PUSH run.** E2E is
`skipped` on PRs into `development` by design, so a green PR says nothing
about e2e. Merge, then read the push run.

## What you CAN do locally, and it is worth doing

`--list` needs a base URL to load the config but never connects, so a dummy
works and proves the specs still collect:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:9999 npx playwright test <spec> --list
```

⚠️ **Do this after every prettier or eslint pass on a spec file.** Both tools
pass happily on a file that collects ZERO tests — see
[[eslint-src-never-linted-tests-and-scripts]], where renaming an
unused `page` fixture made portaliq collect nothing while lint stayed green.
The listing is the only instrument that sees it.

For behaviour rather than collection, stand up your own stack and point
`PLAYWRIGHT_BASE_URL` at it, or verify against the shared container
read-only per
[[verify-a-fix-against-the-shared-container-without-touching-it]].

See also [[hub_tests-that-cannot-fail]] ·
[[pkill-by-name-kills-other-sessions-runs]]
