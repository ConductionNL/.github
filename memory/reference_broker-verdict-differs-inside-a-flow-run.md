---
name: broker-verdict-differs-inside-a-flow-run
description: "RESOLVED: the broker denying inside a FlowRunService run was an UNRENDERED {{placeholder}} sent as a credential id — three layers of swallowed/opaque errors each made it vaguer, ending in a misleading ENOENT"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-01T10:28:40.199Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

2026-08-01, first real tick of the assembled hydra sequencer. **RESOLVED — kept for the diagnostic chain, which is the
reusable part.**

🔑 **THE CAUSE:** `HermiqWorkloadNode` never RENDERED `credentialId`, so the
literal `{{forgeCredential}}` was sent to the broker as an id (hermiq#103).
Nothing was wrong with scope, organisation or the session.

**The observation.** `CredentialBrokerService::request()` with IDENTICAL
arguments (`"35327e7a…", "hermiq", "GET",
"/repos/ConductionNL/hydra/tarball/development", [], null, "admin"`):

    outside a flow run                -> status 200, 5,809,478 bytes
    inside FlowRunService::execute()  -> CredentialAccessDeniedException

🔑🔥 **The reason is `credential not found`** — read from the broker's own log
line (`[CredentialBrokerService] request denied: <reason>`), NOT from the
exception, which always says the opaque `Request not permitted`. **Always get
the reason from `nextcloud.log`; the thrown message is deliberately uninformative
and every guard produces the same one.**

So it is a **LOOKUP failure, not an access denial**. The credential object is
invisible to the broker inside the run. That is a different bug from the one to
look for at Guard 1.

**Ruled out:**
- the user session — `setUser(admin)` + `\OC_User::setUserId('admin')` makes no
  difference; 200 either way outside a run;
- the active organisation — it is `286a9152…` *Default Organisation* in both
  cases, and the call succeeds under it outside a run;
- the credential row itself — `scope: personal`, `owner: admin`,
  `organisation: NULL`, and it resolves fine outside a run.

**Next step:** find where the broker LOADS the credential
(`deny(reason: 'credential not found')`, ~line 527) and compare the object read
under a flow run's context. Suspect an org/RBAC-scoped `ObjectService` read that
excludes an `organisation: NULL` personal credential when a run context is
active. cf. the known split: cookie-session reads are org-scoped, basic-auth
reads are not — they disagree.

⚠️ **It failed SILENTLY at the call site.** `StageDispatchService::fetchToolArchive()`
returns null on any failure so the caller can fall back, so the VISIBLE symptom
was `spawn scripts/run-hydra-gates.sh ENOENT` — a missing FILE, pointing at the
clone rather than the broker.

**What DID work in that run:** `claim-slot`, `slot-gate` and `lock-issue` all
completed inside the flow-scoped run — real flow state, real per-issue lock, no
supervisor.

Related: [[or-broker-hostlocked-proxy-cannot-be-injected]],
[[oc-sources-are-or-objects-not-a-table]].
