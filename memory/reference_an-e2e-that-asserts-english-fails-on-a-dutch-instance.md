---
name: an-e2e-that-asserts-english-fails-on-a-dutch-instance
description: "A spec asserting English UI strings passes in CI and fails on any instance whose admin user language is nl, and the failure reads as a broken feature."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5a10ff28-2812-4391-a2ff-66cc26a33b93
  modified: 2026-09-06T12:01:06.874Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

CI runs these apps in English, so a spec that asserts an English label is green
there forever. On a developer box it is not: Nextcloud stores the display
language per USER (`occ user:setting admin core lang`), and an instance can end
up on `nl` without anyone choosing it.

Measured on humaniq 2026-09-06, `tests/e2e/app-chrome.spec.ts`:

```
admin lang en -> 7 passed
admin lang nl -> 2 passed, 5 FAILED
```

The nav and the reports were entirely correct. The footer simply read
"Documentatie", "Store", "Rapporten", "Functies en roadmap", and

```ts
texts.filter((t) => /Documentation|Store|Reports|roadmap/i.test(t))
```

matches 2 of those 4. `expect(seen.length).toBe(4)` then reports `Received: 2`,
which reads as a missing nav entry. I chased that before noticing the locale.

🔑 **Assert the id, not the label.** Both hooks already exist and neither is
translated:

- `data-testid="cn-nav-entry-<menu id>"` — CnAppNav emits it on every entry,
  main, settings and footer.
- `[role="group"][aria-label="<widget id>"]` — CnDashboardGrid labels every
  dashboard cell with the manifest widget id.

🔑 **Check the locale before believing an e2e failure:**
`docker exec -u www-data <c> php occ user:setting admin core lang`

⚠️ A deliberate exception is fine and should say so: humaniq's "the absence
report filters Dutch statuses in Dutch" asserts `gemeld` ON PURPOSE, because
that is the value the schema stores, and the test exists to prove the filter
uses it rather than an English guess.

Related: [[reports-hidden-option]] (the sibling failure in the same file, where
`getByText("Performance").first()` resolved to a hidden `<option>`),
[[a-red-e2e-job-that-never-started-playwright]].
