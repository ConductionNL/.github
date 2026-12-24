---
name: publicpage-does-not-mean-anonymous
description: "#[PublicPage] means 'no Nextcloud session', not 'intended anonymous' — a third population authenticates itself (JWT) and reads OpenRegister with no NC identity, which both a public rule and an authenticated default get wrong"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T21:18:07.729Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Surveying which schemas a `#[PublicPage]` endpoint names is a far better
instrument than keyword-guessing intent (4 candidates out of 504 by keyword;
**24 unmarked schemas across 9 apps** by endpoint). But the attribute does
**not** partition the results the way it looks like it does.

Measured 2026-08-15, reading the endpoints behind the 24:

* **decidesk (8) — genuinely anonymous.** `OriController` serves ORI 1.4
  JSON-LD for council-information transparency. `Meeting`, `AgendaItem`,
  `Decision`, `Minutes`, `Vote`, `Report` are that standard's published
  entities — the open-government family, like the WOO publication schemas.
* **procest (8) — NOT anonymous.** Its public controllers are the ZGW
  statutory APIs (ZRC/BRC/AC/Subsidieregister) and **every method opens with
  `$this->zgwService->validateJwtAuth($this->request)`**. They are
  `#[PublicPage]` because they carry no Nextcloud **SESSION**, not because
  they are open.

🔴🔥🔥🔥 **That third kind breaks BOTH ways:**

* marking `case`/`decision`/`document` `public` hands statutory case data to
  genuinely anonymous callers — and it gets filed as a security improvement;
* **flipping the absent-authorization default to `authenticated` breaks them
  anyway** — a JWT-authenticated request has no NC user, so the schema refuses
  a caller that IS authorized, just not by Nextcloud.

🔑 So the population is not two-valued. Before any default flip, *an endpoint
that authenticates itself and then reads OpenRegister with no Nextcloud
identity* needs ONE fleet-wide answer.

## ✅ RESOLVED — hydra ADR-085 (2026-08-15), amending ADR-081 §2

**An HTTP surface authenticating by anything other than a Nextcloud session
belongs to OPENCONNECTOR.** Its logic becomes an OpenRegister **flow** the
endpoint triggers; what stays in the leaf app is a register, a schema and
configuration — **no controller**. The population is removed rather than given
an RBAC value: an OC endpoint resolves a real identity BEFORE touching OR, so
every schema is `public` or `authenticated` and nothing falls between.

🔑🔥🔥🔥 **The deciding argument is NOT code duplication — these standards are
NATIONAL.** ZGW, StUF, DSO, Notificaties, iWmo/iJw, Berichtenbox, ORI,
DigiD/eHerkenning are NL-statutory (VNG/Logius/Rijk/Zorginstituut). **A leaf
app that implements one only works in one country** — procest is a
case-handling product, ZGW is the *Dutch statutory shape* of case handling, and
baking the second into the first makes it undeployable abroad because its
CONTROLLERS are Dutch, not its domain. OIDC/LTI/OpenID4VCI are the
international exceptions, already in openconnector.

📏 Census (`hydra/scripts/adr-085-self-auth-endpoint-census.py`): **44
controllers, 210 public methods, 10 apps** — procest 66, pipelinq 45,
portaliq 28, openconnector 25 (the destination), shillinq 14, doriath 14,
openregister 8, hermiq 6, launchpad 3, scholiq 1.

⚠️ **ADR-081 §2 said the opposite** ("stays in the owning app"). It grouped by
*the caller is not a browser* and concluded a PORTAL would break them — true,
and untouched. But "not portaliq" was read as "therefore the owning app". The
tell was in its own table: openconnector listed as a **standing exception with
40 endpoints of exactly this kind**. 🔑 **an exception that large is usually a
category.**

⚠️ Machinery already exists — `/api/endpoint/{_path}` →
`EndpointsController::handlePath`, endpoints ARE OR objects
(`EndpointService::handleRequest(ObjectEntity …)`), `triggerFromFlow()`,
`AuthenticationService`. Missing was the RULE, not the capability.

🔴 **The dangerous migration failure is SILENT** — an endpoint that still
answers 200 and no longer checks the credential. Watch the NEGATIVE test fail.

⚠️ The survey is a **FLOOR**: it sees one file (procest's public endpoints
name `agendapunt`/`raadsdocument`/`vergadering`, which live in
`ori_register.json` — cross-register reads are real), only reads registers an
app ships itself, and matches case-insensitively but not by plural.

✅ Script + write-up: `openregister/docs/rbac-unmarked-schema-audit.md` and
`docs/scripts/rbac-public-endpoint-survey.py` (PR #2511).

⚠️ opencatalogi, softwarecatalog and pipelinq measure **zero** unmarked hits —
the apps most obviously "public" were already fully declared, which is why
keyword intuition found nothing useful.

Related: [[openregister-contract-programme]] · [[sync-endpoints-db]] (the
`#[PublicPage]` / `@PublicPage` two-spelling trap — a sweep counting one
reports ZERO for the other).
