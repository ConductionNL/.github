---
name: a-stub-never-fires-when-the-real-class-is-cloned
description: "App CI clones openregister at ref development, so a class_exists()-guarded stub never applies — extending a shared class is a cross-repo merge-ORDER dependency"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T08:54:25.207Z
  hub: hub_platform
  visibility: public
---

🔴 **A `class_exists()`-GUARDED STUB IS DEAD CODE IN CI, BECAUSE CI CLONES THE
REAL THING.**

Measured 2026-08-19. App workflows pass:

```yaml
additional-apps: [{"repo":"ConductionNL/openregister","app":"openregister","ref":"development"}]
```

So `OCA\OpenRegister\Mcp\Attribute\McpTool` **exists** in CI, the stub's
`if (class_exists(...) === false)` guard is false, and the stub never loads.
The version that governs is whatever is on openregister's **`development`**
branch — not the stub, and not your feature branch.

## The consequence: adding a parameter to a shared class is ORDERED work

Adding `subject`/`action` to `#[McpTool]` meant every consuming app failed with

```
Unknown named parameter $subject
```

…while passing **locally**, where `custom_apps/openregister` is the checkout
carrying the change. 🔑 **local-green + CI-red on a shared symbol = the shared
repo has not merged yet.** Merge the shared repo to `development` FIRST, then
re-run the consumers. Opening all the PRs at once is fine; merging them in
any order is not.

⚠️ Update the stub anyway — it is what runs when the real app is absent — but
do not expect the stub to make CI green.

## Two more traps found on the same path

- **There can be MORE THAN ONE stub of the same class.** docudesk has
  `tests/stubs/OpenRegisterStubs.php` (phpunit loads it) *and*
  `tests/stubs/openregister-mcp.stub.php` (phpstan loads it). Updating one made
  the suite green and left phpstan red. 🔑 A green *unit* suite does not prove
  the *static analyser's* copy is in sync — they load different files.
- **My sweep for the second stub missed it**: I grepped `class McpTool`, that
  file says `final class McpTool`. The narrower literal matched where the
  broader search did not run at all. **Run a CONTROL** — grep a file you have
  definitely already edited and confirm the pattern matches it — before
  believing a zero. (I did, and it caught a broken pattern immediately.)

See [[stub-must-mirror-the-real-class-method-surface]] and
[[test-doubles-pinned-to-a-signature-that-moved]].
