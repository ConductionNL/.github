---
name: llm-reconstructed-vendored-library-red-flag
description: "A subagent 'vendoring' 1758 lines of a third-party algorithm 'verbatim from upstream' is a training-data reconstruction — never merge it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 56504b3e-452c-4b64-8fa7-48b424e9f821
  modified: 2026-07-23T21:53:19.823Z
  hub: hub_git-safety
  visibility: public
---

🔥🔥 **When an agent adds a large third-party source file under `lib/Vendor/` and
its header says the body is "otherwise UNCHANGED from upstream (verbatim)", that
is almost certainly reconstructed from training data, not copied.** An agent has
no network fetch of the upstream file in these runs — it *typed* it.

Observed 2026-07-23 on docudesk `signature-verification-portal`: a sonnet apply
agent vendored **1758 lines** of `kazuhikoarase/qrcode-generator`
(`lib/Vendor/KazuhikoArase/QrCode.php`, wired via a composer `classmap` entry)
to render the verification QR stamped on signed PDFs. Its own docblock admitted
it **could not verify scannability** ("no camera, no QR decoder available").

Why this must never merge:
- **Correctness unverifiable.** Reed-Solomon + mask scoring + alignment
  placement; a single wrong constant yields QR codes that silently don't scan.
  Nothing in the repo's test suite can catch it.
- **Licence/attribution.** The file carried no upstream licence text. Vendoring
  third-party code without its licence is a compliance defect — doubly bad in a
  government product (docudesk is EUPL-1.2, sold to gemeenten).
- **Supply chain.** A hand-typed crypto-adjacent blob is unreviewable and
  unpatchable; no `composer audit` coverage, no upstream CVE tracking.

**Correct move:** require a real composer package (`endroid/qr-code`,
`bacon/bacon-qr-code`) — or cut the QR requirement from the first slice and ship
the rest. I preserved the branch UNMERGED with the blocker in the commit message
rather than landing it.

**Generalise:** treat any agent-authored file >few-hundred lines that claims to
reproduce a known third-party algorithm as unmergeable until replaced by a real
dependency. Same family as [[no-mock-fixes-real-functionality]] and
[[verify-subagent-claims-before-filing]] — the agent produced something
that *looks* complete and is actually unverifiable.
