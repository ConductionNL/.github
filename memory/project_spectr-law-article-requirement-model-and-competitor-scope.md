---
name: spectr-law-article-requirement-model-and-competitor-scope
description: "Ruben's April 2026 Specter design decisions: laws and standards are read article by article from official sources (not stored as text), each article yields requirement koppelobjects that carry the AI rationale and point to canonical features tied to application types, and competitor scope includes allies and La Suite"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: prompts-2026-04.md
  visibility: public
---

Decisions Ruben gave in the concurrentie-analyse (Specter) repo on 2026-04-18:
- **Sources.** Dutch laws come from the official XML/API by BWB number, discovered by web search from now on; EU law also has an API and should be used. For a standard, hunt for its real source: most are RFC-like spec files that can be analysed properly.
- **Model.** Article texts are not stored; they are only read to derive requirements. Each article gets **requirement** koppelobjects (article to requirement to canonical feature), and the requirement stores why the AI thinks it is a requirement. Per article (law and standard) the UI shows its requirements, their features and the application types those features link to. Standards get the same detail layout as laws (compliance bar plus article list).
- **Compliance gaps.** Canonical features from laws, standards, NL standards and GEMMA are tied to application types and count in feature scoring, so missing compliance shows up as a gap on competitors.
- **Resumable.** Track which articles have been processed so a run can resume.
- **Scope.** Monitor not only our own apps but also allies (EuroOffice, Nextcloud core apps, Intrafox) by comparing competitors with each other rather than adding an app type. Track ecosystems (WordPress, Nextcloud, Odoo, La Suite, openDesk, Google Workspace, Azure, ...) with index and detail pages, numeric and SWOT comparison, plus markets (education, healthcare).
- **La Suite is a competitor**: "La Suite builds its own things, does not adopt, and is certainly a competitor" (2026-04-18).

**Why:** the point of Specter is to show which features and compliance obligations each app type needs and who covers them.
**How to apply:** when extending Specter/spectr ingestion of laws or standards, keep the article to requirement to feature chain and the rationale field; do not store article bodies.

Related: [[spectr-nextcloud-replatform]] [[spectr-data-ingestion-and-cron-gap]] [[specter-coverage-mapping]]
