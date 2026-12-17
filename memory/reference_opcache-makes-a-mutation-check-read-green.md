---
name: opcache-makes-a-mutation-check-read-green
description: "Two mutation checks passed because the PHP container still served the cached, unbroken code; turn opcache revalidation off before trusting a mutation result"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

2026-09-11, launchpad #616. An agent broke the product 11 ways to prove its new
e2e could fail. Two came back GREEN. The cause was not the tests: the throwaway
Nextcloud container cached PHP files for 60 seconds, so the run still executed
the unbroken code.

🔑 Before any mutation check against a PHP container, set
`opcache.validate_timestamps=1` with `opcache.revalidate_freq=0` (or disable
opcache). Then re-run every mutation that could have been affected.

This is [[a-guard-test-must-be-mutation-checked]] one level down: the mutation
check itself has a silent-no-op mode, and its symptom is the reassuring one.

## Second instance the same day, from another session

Six mutations in one run came back green against `nextcloud:34-apache`, all
void: `opcache.revalidate_freq = 60` meant the edited PHP was never live. It
also hid a real hole in one test, because the stale run had PERSISTED a value
the test then read back, so the data was wrong as well as the verdict.

🔑 Two sources in one day makes this a rule, not an anecdote. Prevention is
`opcache.validate_timestamps=1` + `opcache.revalidate_freq=0` in the container.
Detection, if you inherit a container you did not configure: flush with
`apachectl -k graceful`, then PROVE the mutation is live with a direct API probe
before trusting anything the run says.
