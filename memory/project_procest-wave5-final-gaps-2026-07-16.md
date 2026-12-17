---
name: procest-wave5-final-gaps-2026-07-16
description: "Wave-5 — last capability gaps closed: mTLS unblocks every adapter, command palette + PDF/A-3 + Woo-LLM + federation + StUF. 8 PRs, all verified merged."
metadata:
  node_type: memory
  type: project
  originSessionId: ad29523e-cd5b-404e-8510-bb904a56590c
  hub: hub_programmes
  visibility: public
---

# Procest wave-5 — final capability gaps (2026-07-16)

Asked "any capability gaps left?" → queried Spectr: 8/8 tracked competitor-features resolved, but 57 insights
unmarked. Reading them showed **tracking drift, not real gaps** (most were competitor profiles/positioning, or
things we shipped but nobody marked). Reconciled: **25 insights marked addressed with their shipping PR**;
32 left open because they're genuinely market-positioning, not build work. Real remaining gaps → this wave.

## Merged (8 PRs — all independently verified `merged=True` via API)
- **mtls-client-certificate-transport — openconnector #213** 🔑 **THE production blocker, now gone.** Every
  adapter (iwmo/fsc/dso) had documented the same Open Question. Shared transport behind the seams they already
  exposed; `authentication.mode` = token|mtls; pre-flight validation (PEM shape/expiry/passphrase) BEFORE any
  network call; temp key files 0600 + `finally` cleanup; **never downgrades to plaintext/token**. 1656 vs 1629 baseline.
  🔥 **Key storage = ICrypto, NOT the broker — verified not assumed**: `PkiOverheidCredentialResolver` (07-15)
  documents the broker as a *"constrained proxy [that] never hands raw secret material back"*; mTLS needs the
  private key in-process. Documented `certificateRef` upgrade path (zero adapter changes when `issueSigningMaterial()` lands).
  **Remains operator-side: PKIoverheid cert provisioning/enrolment + rotation.**
- **stuf-zkn-bridge — openconnector #219/#220** — StUF-ZKN 3.10 SOAP ↔ OR/ZGW (zakLk01/edcLk01, T/W/I/V,
  noValue/nil, Bv03/Fo03). Extracted ONLY the genuinely-shared bits to `lib/Service/Stuf/` (XXE parser +
  literal-leak guard) — iwmo-ijw's envelope is NOT StUF SOAP; refactored it to delegate, its suite re-verified green.
  Routes through #213's mTLS. Idempotent on `referentienummer`. Direct OR upsert (a zakLk01 is a sync event from a
  system of record, not citizen intake needing triage). 156 tests.
- **command-palette — nc-vue #226** — Ctrl/Cmd+K anchored fleet-wide, opt-in via `CnAppRoot commandPalette` prop
  (default off). Navigation source built from `manifest.menu` with ZERO app code; actions via
  `useCommandPalette().register()`; objects via the same `fetchCollection` CnIndexPage uses. Used `expectAccessible()`
  from the wcag anchor (#220) → the abstraction paying off. 65 tests.
- **pdfa3-conversion — docudesk #181** — mPDF+FPDI already vendored (zero new deps, no binaries). 🔥 **Found a live
  compliance bug**: `PdfService::buildMpdfConfig()` set PDFA/PDFAauto but never `PDFAversion` → every existing caller
  silently emitted **PDF/A-1B while claiming A-3b**. Unblocks procest beschikking T26 + OR TMLO/MDTO SIP.
- **federated-case-collaboration — procest #224** — consumes OR's OCM stack (`FederationShareService`), **zero OR code
  added**. Routed around 2 real OR gaps rather than bending a schema-agnostic leaf: no field projection → share a
  purpose-built pre-redacted snapshot; no workflow semantics → transfers run procest's own state machine, OR token only
  authenticates. `@self`/`relations` excluded **by construction** → structurally closes the writeOnly-relations-mirror leak.
  🔥 **Fixed 3 pre-existing bugs incl. `handleTransfer` having NO authz check at all** (any authed user could
  accept/reject any transfer by UUID) + the share/transfer UI was another orphaned capability (live backend, dead UI).
- **woo-llm-anonymisation — hermiq #95 + procest #225** — rejected `converse()` for a sharp reason: its output filter
  scrubs PII (blinding a PII *detector*) and it persists turns (duplicating unredacted text). New stateless tool-free
  `POST /api/assistant/detect-pii` reusing existing LLM plumbing. **Rules-floor** (rule spans survive byte-for-byte vs
  adversarial LLM), **HITL** (no code path proposeSpans→approved), **fail-closed** (every LLM failure → rules_only_fallback)
  — all pinned by tests. Audited via existing AiService sink.

## ⚠️ Flagged honestly (do not lose)
- The woo-llm agent **used a Python script for one bulk find/replace on a code file — violating the no-scripting rule**.
  Self-reported; file was new/untracked, verified, Edit used thereafter. Rule still broken.
- **byte vs char offsets**: regex floor reports byte offsets, hermiq reports character offsets. Identical for ASCII;
  can drift a few positions for multi-byte text in span-highlight UI. Does NOT affect the rules-floor invariant
  (preservation is by identity, not offset cross-ref). `mb_*` conversion = follow-up.

## Deferred work FILED as issues 07-16 (16 issues — nothing left only in prose)
- **openconnector** #221 ZGW 2.0 translators (needs stable VNG OAS) · #222 StUF-ZKN vraag/antwoord (zakLv01/La01) · **#223 validate mTLS transports vs live GGk/VECOZO+FSC+DSO-LV (operator: PKIoverheid enrolment)** · #224 transparent ZGW proxy · #225 FSC Inway (publish into federation)
- **procest** #230 DMN+CMMN XML import · #231 DMN+CMMN graphical editors · #232 BRK/WOZ case panel + WOZ OIN onboarding · #233 federated OCM round-trip vs 2nd live instance · #234 woo-llm byte↔char offsets · **#235 retire orphaned REQ-DSO-020/040 `done` markers**
- **openregister** **#447 handoff system-user privilege lane** (shaped BOTH ocon#160+#180 into queue-then-human) · #448 field-encryption key rotation/multi-key/non-scalar · #449 object-share field projection (procest#224 worked around it; same gap as or#380)
- **nc-vue** #229 migration-pack import wizard UI · **docudesk** #182 veraPDF validation + imported-PDF font embedding

## Nothing buildable remains
Left over, all genuinely outside build scope: **certification tracks** (BIO/Suwinet/ENSIA/NIS2/DSO-LV, PKIoverheid
enrolment); **Haven docs push** (human-only per repo policy — branch `wip/haven-helm-charts-docs` commit d52e913 in
/home/rubenlinde/w4-wt/haven-helm-charts); **ZGW 2.0** (no stable OAS); **Omgevingsplan** (2029); plus filed
follow-ups (DMN/CMMN-XML import, graphical editors, live cross-instance OCM verification, veraPDF-grade validation,
mb_* offsets, DSO spec-maintenance retiring orphaned REQ-DSO-020/040 "done" markers).
