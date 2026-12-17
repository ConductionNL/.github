---
name: mutation-test-through-a-bind-mount-shipped
description: "A sed -i run INSIDE the nextcloud container to neuter a condition for a mutation test rewrote the repo file — the app path is a bind mount — and the disabled feature was committed and pushed; phpstan's 'always false' was the only instrument that caught it"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-15T05:50:20.029Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

2026-08-15. I added a per-file size ceiling to openconnector, mutation-tested it
by neutering the condition, and **shipped the neutered version**:

    if (false) {          // <- committed AND pushed to development

## Why every check agreed it was fine

`/var/www/html/custom_apps/<app>` in the nextcloud container **IS the checkout**
(a bind mount). So `docker exec … sed -i …` rewrote the file **on the host**. My
"restore" was `docker cp <host file> → container`, which copied the
already-mutated host file back: both sides matched, and nothing looked wrong.

* `php -l` — passes, `if (false)` is valid PHP.
* The two CONTROL tests — pass either way. A disabled ceiling saves every file,
  which is exactly what "ceiling above the file size" and "ceiling off by
  default" assert. **Controls written to prove a feature works cannot detect the
  feature being switched off.**
* I did not re-run the tests after restoring, which would have caught it.

🔑🔥🔥 **phpstan's `If condition is always false` was the ONLY instrument that saw
it** — a reminder that a static check earns its keep exactly where the dynamic
ones are blind.

✅ **Never mutate through a bind-mounted container path.** Mutate the HOST file,
deploy, revert the HOST file, deploy again — and **re-run the tests after the
revert**, treating the revert as a change that needs its own green.

⚠️ 40 paths under `custom_apps` are bind-mounted in this environment, so this
applies to every app, not just openconnector. Same family as
[[hermiq-bindmount-docker-cp-writes-checkout]].

Related: [[api-green-is-not-ui-green]]
