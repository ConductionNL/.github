---
name: the-signing-failure-is-two-different-problems
description: seven fleet apps fail Prepare signing credentials for TWO different reasons, and the workflow's own echoed script text makes a grep report the wrong one
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

`Prepare signing credentials` runs **two** checks with two different messages,
and the fleet's failures split across BOTH. Verified 2026-08-31 against the
Actions secrets API (names only — the values are unreadable):

| apps | CERT/KEY secret | fired check |
|---|---|---|
| humaniq, versioniq, planninq | **absent** | *"has no NEXTCLOUD_SIGNING_CERT secret"* |
| learniq, decidiq, buildiq, keepiq | **present** | *"is set but does not contain `-----BEGIN ... CERTIFICATE-----`"* |

Those three are exactly the apps added to the fleet on 2026-08-25 (18 → 21).
They were never given the **repository-level** secrets when they joined.

🔴 **The grep trap.** The runner echoes the step's script body, so BOTH error
strings appear in every log whether they fired or not. Grepping for the message
text reported "is not set" for all seven — the `echo` on line 9705, not an
error. Only `##[error]` lines are fired: line 9725 was the real one. Same shape
as [[grep-for-a-setting-matched-the-comment-about-it]].

⚠️ What the second message does NOT tell you: `printf '%s\n'` writes the value
on one line and the grep is unanchored, so a value with literal `\n` instead of
newlines still MATCHES and passes — then dies inside phpseclib with
`base64_encode(): ... false given`. So this failure means the BEGIN marker is
absent from the value entirely (unpasted header, double base64, or the key put
in the cert slot), not merely mangled.

**How to apply:** never describe this failure as one problem. Check the secrets
API for existence first, then anchor on `##[error]` for which branch fired.
Secrets cannot be read, so "malformed how" is always a hypothesis, not a
finding.

Related: [[seven-fleet-apps-cannot-publish-a-release]].
