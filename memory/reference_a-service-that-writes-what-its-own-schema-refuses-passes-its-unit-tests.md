---
name: a-service-that-writes-what-its-own-schema-refuses-passes-its-unit-tests
description: "Live pass 28 Sep 2026 found four merged, unit-green fixes that could never run: each service wrote a payload its own register schema rejects (null where date-time, a 70-char config key, a field the schema does not have, an enum value that does not exist)"
metadata:
  type: reference
  node_type: memory
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-28T18:37:40.649Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

Fix wave 2 live pass, batch 2 (28 Sep 2026): every recipe that reached the code passed, except four that could not be reached at all.

| issue | the mismatch | since |
|---|---|---|
| integriq#2261 | `generateKey()` writes `rotatedAt: null`; the schema allows only a date-time string, so no LTI key can ever be saved | August |
| learniq#1232 | app config key `learniq.credential.signing.public.<uuid>` is 70 chars; Nextcloud's limit is 64, so key-status and generate-key 500 | May |
| shillinq#1753 | the purchase-order service writes `lifecycleState`; the schema's lifecycle field is `statusCode` | unknown |
| shillinq#1754 | the rejected-e-invoice listener looks up role `ar-controller`; the membership role enum has no such value | unknown |

Each one blocked a fix merged the same day (#2238/#2243, #1178, #1738, #1743) and each of those fixes had green red-then-green tests. The tests built the payload by hand and asserted on the service's behaviour; nothing ever validated the payload against the schema fragment the app ships.

**Why:** a unit test that constructs its own input can only check that the service does what the test author expected. The contract that matters at runtime is the register schema, and it is a JSON file in the same repo, so the test could have loaded it.

**How to apply:** for any write into an OpenRegister schema, one test must validate the exact payload the service produces against the real schema fragment (load it from `lib/Settings/*.json` or `openspec/registers`, run the same validator OpenRegister uses, assert no violation). For app config keys, assert `strlen($key) <= 64` for a real uuid. A live check on the dev instance after a merge is the backstop, not the test. Related: [[a-listener-test-that-fakes-the-event-hides-a-wrong-accessor]], [[a-double-that-adds-a-method-the-real-class-lacks-can-only-pass]], [[hub_tests-that-cannot-fail]].

- Fix for the 70-character config key (learniq PR #1239, 28 Sep 2026): `SigningKeyConfigKey::forTenant()` builds `signing.<kind>.<first 32 hex of sha256(tenantId)>`, at most 52 characters. The red test uses an IAppConfig stub that throws above 64 characters, like `\OC\AppConfig` ("key is too long (64)"). Make test doubles enforce the 64-character limit. The same family hit `oc_file_locks.key`: see [[a-lock-key-over-64-characters-surfaces-as-a-403]].
