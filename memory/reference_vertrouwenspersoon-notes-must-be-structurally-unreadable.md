---
name: vertrouwenspersoon-notes-must-be-structurally-unreadable
description: "A school vertrouwenspersoon's notes must be walled off by structure, not a 'confidential' label: confidentiality is not absolute and the file is destroyed after the complaint; learniq #1025 models it"
metadata:
  type: reference
  node_type: memory
  hub: hub_business
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Researched for learniq, 2026-09-27.

The confidential counsellor's confidentiality is not absolute: suspected sexual abuse must be reported regardless, the counsellor can be compelled to testify, there is no statutory retention period, and the file is destroyed after the complaint closes (except an anonymised annual-report entry). So the notes must be structurally unreadable for school leaders, mentors and compliance officers.

Built as learniq #1025: scope `confidential-counsellors`, schema `ConfidentialNote`, readable only by the author (while in that group) and people the author names; no school group in its rules, no relations, no search, hard delete. Staff role tags (#1018) grant no access (decision D18).

**How to apply:** for any "confidential" pupil data, design the access rules so no management role can read it, and test that with a leader account.
