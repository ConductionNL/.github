---
name: registered-is-not-reachable
description: Nextcloud advertises a TaskProcessing provider whether or not its backend is reachable — and a published docker port is silently inert on an internal:true network
metadata:
  node_type: memory
  type: reference
  originSessionId: 714b42bd-1355-4852-af2e-c00fbec60270
  modified: 2026-08-20T21:09:31.820Z
  hub: hub_platform
  visibility: public
---

🔴🔥 **`registerTaskProcessingProvider()` SUCCEEDS WHETHER OR NOT THE BACKEND
EXISTS.** 2026-08-20, hermiq: `core:audio2text` and `core:text2speech` were
offered to Assistant, Talk and every other consumer for months while the speech
sidecar was unreachable from the Nextcloud container. Registration is a
declaration, not a probe.

🔑 **THE TELL WAS THE QUEUE COUNT.** `occ taskprocessing:task:list` held exactly
one task ever, of a different type — **zero `core:audio2text` tasks had ever
been scheduled**. A capability with no traffic at all is a capability nobody has
ever successfully used. Check the queue before believing the capability list.

## Three defects, each hiding the others

1. **The provider rejected the input NC sends.** `process()` accepted raw bytes
   and stream resources; Nextcloud hands an **`OCP\Files\File` node**. Every task
   failed with `No audio was supplied to transcribe.` before a byte left PHP.
   The unit suite was green — it asserted the two shapes nobody sends.
2. 🔴 **A PUBLISHED PORT IS INERT ON AN `internal: true` NETWORK.** Docker cannot
   NAT into a container attached only to an internal network and says nothing:
   `docker ps` shows a bare `8000/tcp`, `docker port <c>` prints **nothing**, no
   host process listens. The compose file's `ports:` and its network jail
   contradicted each other and the network won, silently.
3. **Nothing had joined the sidecar's network**, so `speech_base_url` named a
   host that resolved from nowhere.

🔑 **To reach a jailed container, JOIN ITS NETWORK — do not publish a port and do
not give the container a route:**
`docker network connect <project>_speech-jailed <nextcloud-container>`.
The jail survives: verify with `/proc/net/route` inside the jailed container
(no `00000000` destination = no default route) and an outbound call that still
fails. `ip` is often absent — a fallback `echo "NO DEFAULT ROUTE"` is NOT
evidence.

## Verify through the layer that ships

A sidecar round trip proves the sidecar. It says nothing about the provider in
between. Schedule a real task via OCS `/taskprocessing/schedule`, run
`occ taskprocessing:worker --once`, and require `STATUS_SUCCESSFUL` with output.

See also [[gates-that-lie-about-their-own-subject]] and
[[a-diff-scoped-gate-passes-by-not-looking]] — same family: a check
that never ran looks exactly like one that passed.
