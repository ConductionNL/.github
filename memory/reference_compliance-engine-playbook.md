---
name: compliance-engine-playbook
description: Reusable methodology for building a compliance rule-engine in any fleet app; kickoff goals written for hrmq + scholiq
metadata:
  node_type: memory
  type: reference
  originSessionId: 6922df16-52d5-4fdb-92e2-a4ba713fa5fb
  hub: evergreen-refs
  visibility: public
---

The shillinq compliance-rule-engine (see [[shillinq-rule-engine-compliance]]) is a **reusable methodology** to repeat per app domain. The user asked (2026-06-21) to write it up as goals for **hrmq (HRM/labour)** and **scholiq (LMS/education)** to run in SEPARATE sessions — NOT this session.

Self-contained kickoff briefs written (uncommitted, on disk in each repo root):
- `apps-extra/hrmq/COMPLIANCE-ENGINE-GOAL.md` — HRM domains: EU labour directives (working-time/pay-transparency/work-life-balance/posted-workers/equal-treatment), ILO, GDPR-employee-data, OSH, NL labour law (BW7/WAB/WML/WAZO/CAO/DBA/Pensioenwet), **payroll/loonheffing** (the set shillinq routed → hrmq). Object types Employee/EmploymentContract/Payslip/WorkingTimeRecord/LeaveRequest etc.
- `apps-extra/scholiq/COMPLIANCE-ENGINE-GOAL.md` — LMS domains: WCAG 2.1/2.2 AA + EN301549 + EAA (densest machine-checkable seam), SCORM/xAPI/cmi5/LTI/QTI/Europass, EQF/NLQF/ECTS, GDPR-for-minors, ESG/NVAO/Onderwijsinspectie QA. Object types Course/LearningObject/Enrolment/Assessment/Certificate/Competency etc.

THE METHODOLOGY (copy from shillinq `lib/Standards/`, `lib/Service/Rule*`, `lib/Command/Rules*`, `lib/Lifecycle/RuleComplianceGuard`, `lib/Reporting/`):
1. static versioned rule corpus (JSON, NOT OpenRegister) — {id,domain,jurisdiction,framework,source,statement,severity,machineCheckable,effectiveDate,sourceUrl}.
2. honest machineCheckable correctness pass (sub-agent fan-out).
3. RuleEngine auto-discovering per-domain CheckProvider classes (checks()+seedSpec(), optional SeedsObjects) + jurisdiction gating.
4. lifecycle guards block transitions on mandatory violations.
5. seeder + `occ {app}:rules:seed-testdata`; audit + `occ {app}:rules:audit` (coverage=enforced÷machine-checkable).
6. scope discipline: target 100% of IN-SCOPE; route out-of-scope to right app; never fabricate vacuous checks.
7. scale via multi-agent workflows: author→adversarial-verify per domain (verify catches vacuous always-true, invalid/dup ids, slug collisions, un-seeded new types).
8. Reporting&Compliance UI: PHPOffice via OpenRegister (PhpWord/PhpSpreadsheet+dompdf), no new office dep.

GOTCHAS: OR schema property-add needs version bump + app re-enable; lower(slug) collisions → unique obj-type names; seedObjects only on empty types (seedSpec backfills existing); phpcbf -u root; jurisdiction-dormant rules are real but unexercised on one tenant.
