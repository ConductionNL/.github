---
name: woo-requests-are-owned-by-dossiq
description: "Ruben, 5 Oct 2026 (Woo decisions D1-D13): dossiq owns the Woo request and its refusal grounds with no fallback in opencatalogi; redaction safeguards live in openregister; dossiq and portaliq count in the OpenWoo stack"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Three apps had specified the Woo request: opencatalogi (intake built in #1736 on the OpenRegister term engine), filinq (`woo-request-workflow`, its own deadline logic) and dossiq (a live, built Woo case type with routing, notices and objections). Ruben decided on 2026-10-05:

- **D1/D12: dossiq owns the Woo request, no fallback.** opencatalogi forwards each request to dossiq and mints nothing itself; a failed forward is a retryable error. Without dossiq the request routes answer 404 and the settings say dossiq handles requests. Installs running opencatalogi without dossiq lose request intake (stated in the change and in release notes). opencatalogi keeps publishing the decision and its documents.
- **D3: the Woo refusal grounds move to dossiq.** Four disagreeing lists existed (dossiq code 10, dossiq `woo-case-type` 12, opencatalogi 15, filinq 19); a person must settle them against the law before seeding. A read-only fallback stays only for citing a ground on a redacted passage. TOOI value lists stay in openregister.
- **D2: redaction safeguards (filinq REQ-RWB-01 verifier, REQ-RWB-02 person-must-check, always/never-redact lists) move into openregister**, so every caller of the anonymise pipeline gets them.
- **D13 (and earlier): portaliq and dossiq join the measured OpenWoo stack column.**

**Why:** three specs for one capability means cloud agents build it three times; dossiq already had most of it, so this is a migration, not new building.
**How to apply:** route any Woo request, deadline, objection or refusal-ground work to dossiq; never add request intake to opencatalogi or filinq. Pair with the generic-code rule: build Woo as case type plus config.

Related: [[procedures-are-configuration-code-is-generic]] a private note

- D3 settled 9 Oct 2026 (decision 133). There are 21 citable refusal grounds from the Woo in force from 15 Aug 2026 (BWBR0045754): filinq's 19, plus 5.4 and 5.4a lid 1.
- There are 4 group nodes with `citable: false`, and `validate()` accepts leaves only. Each ground has a `kind` (absolute, relative or temporary). Old dossiq code 5.2.4 maps to 5.2.1.
- The kind placement of 5.2.1, 5.2.2, 5.4 and 5.4a.1 is the agent's reading, not Ruben's.
- File: `~/memcap-work/build-all/dossiq/woo-refusal-grounds-D2-draft.md`.
