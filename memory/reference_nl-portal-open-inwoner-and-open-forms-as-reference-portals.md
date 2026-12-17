---
name: nl-portal-open-inwoner-and-open-forms-as-reference-portals
description: "Reference portals for Dutch resident 'mijn omgeving' design (researched 2026-10-02): NL Portal moved to the github.com/nl-portal/nl-portal monorepo and uses @gemeente-denhaag CSS; 'inwonersportaal' is most likely Maykin's Open Inwoner Platform; Open Formulieren has no resident 'my forms' list"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

From the portal-design research lanes, 2026-10-02 (full reports with source URLs: `~/memcap-work/portal-design/nl-portal/report.md` and `oip-forms/report.md`).

- **NL Portal (Den Haag)**: now one monorepo, `github.com/nl-portal/nl-portal` (frontend/, backend/, documentation/); `nl-portal-frontend-libraries` is the old home. React 19, Apollo 4, Form.io for forms, ~38 `@gemeente-denhaag/*` CSS packages plus `@utrecht/component-library-css`. `mijn.denhaag.nl` redirects to the login-gated `klantportaal.denhaag.nl`, so no live signed-in screen was seen.
- **"Inwonersportaal"**: no product by that name in the NL DS community; most likely the **Open Inwoner Platform** (`github.com/maykinmedia/open-inwoner`, for Dimpact; demo openinwoner.nl). Django + htmx, thin NL DS usage. Closest NL DS reference: `nl-design-system/mijn-services` Storybook.
- **"Mijn formulieren"**: no such product; most likely **Open Formulieren**, which has no resident list of unfinished forms (open issue #2775), so that screen is a portal's job.
- NL Design System lists **101** components (nldesignsystem.nl, 2026-10-02); about 20 had no reference implementation.

**How to apply:** when a stakeholder names one of these, confirm which product they mean before comparing; treat these as design references, not as code to depend on.

Related: [[portal-design-programme]] a private note

- 2026-11-23 harvest (session e7f5038b, 8 Oct 2026): NL Portal (monorepo 4.0.0, 6 Oct, plus archived repos, read by grep) has NO folder setup for files: documents hang flat under a case, message, decision or product in one "Documenten" download list; uploads only inside a task form. When Ruben says "folder" he means the VISUAL: NL Portal's Den Haag case card, a folder with a tab top left and a sheet peeking out top right, greyed when finished (portaliq's code already rendered it; the Mijn zaken boards now use it). Ruben's steer the same day: Open Formulieren and Open Inwoner functionality "should be supported through portaliq". That reverses about twelve Open Inwoner rows portaliq's parity matrix had marked "decided no" in September (self-check questionnaire, shared plan with a caseworker, appointments, newsletter, contact history, waste calendar and other address services, map, feedback); they were drawn as portaliq boards marked "nog geen portaliq-spec" and need OpenSpec changes before building. nldesignsystem.nl has no template pages itself; templates live in its backlog discussions and the `mijn-services` Storybook.
