---
name: english-code-and-portaliq-owns-message-box
description: "All code must be English — no Dutch identifiers; and a message box is an abstract capability Portaliq provides, never something a specific app implements"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-10T20:53:18.736Z
  hub: working-style
  visibility: public
---

## 2026-08-08 — Ruben, on finding `Berichtenbox*` classes in pipelinq

> "Im sorry but berichtenbox anything sounds like we are using dutch in our code again, all code
> should be english. Also a messag box is something that should be provided in abstract by portaliq
> and not by a specific app"

**Two separate rules.**

### 1. All code is English

No Dutch identifiers — classes, methods, properties, schema names, register fragments, route names.
"again" signals this is a **recurring regression**, not a one-off.

⚠️ **Do not mass-rename on this rule without separating three cases**, because they have different
right answers:

| case | example | action |
|---|---|---|
| Dutch used where an English word exists | `BerichtenboxService`, `berichtenbox-templates.json` | **Rename to English** — the violation |
| An **external product's proper name** | Logius/MijnOverheid *Berichtenbox*, Stripe, DigiD | **Keep, but confine it to the adapter** — an adapter names a vendor system, not a domain concept |
| **Standardised** domain terms from a published spec | ZGW `Zaaktype`, `Besluittype`, `Catalogus`; BBV `Taakveld`, `Verplichting` | ⚠️ **SUPERSEDED 2026-08-10 — see below. Rename these too.** |

### 🔴 RE-CONFIRMED 2026-08-10 (second time, same day) — and I nearly reversed it

Hours after the correction below was written, I hit shillinq#495 (a 56-file
Verplichting→Commitment rename) and **read only the row above's original text,
not the correction under it.** I then told the user "#495 cites you, but my note
says standardised terms are never renamed — which governs?" and offered "keep it
Dutch" as the option my note supported. He picked it. **That answer was
manufactured by my own framing:** I had presented a superseded line as current
and withheld his own verbatim instruction. Re-asked with the quote on the table,
the answer was **rename to English**, as it had been all along.

🔑🔥 **An index line or a table row is not the memory — the correction under it
is.** Read to the bottom of the entry before quoting it as policy.
🔑🔥 **When a PR cites the user against me, assume the PR read something I
haven't** rather than that it misquoted him. Check before contradicting it.
⚠️ I also told a sub-agent mid-flight that #495's premise was wrong. Correcting
it required a second message chasing the first. **Verify, then instruct.**

### ⚠️ 2026-08-10 correction — the "standardised term" exemption was WRONG

On shillinq's `Verplichting`, I applied row 3 and chose between two *Dutch*
spellings (`verplichtingNummer` vs `verplichtingsnummer`). Ruben:

> "that still leaves dutch words like verplichting in code and schema's WE DO NOT WANT THAT"

**There is no standardised-term exemption for internal code and schemas.** BBV /
ZGW Dutch terms get **English** identifiers like everything else. The exemption
that survives is only the *adapter* one (row 2), extended to statutory wire
formats: BBV/SBR/XBRL/IV3 **export field names** may stay Dutch **inside the
mapping layer**, because those names are fixed by law on the wire — but the
internal schema property and the PHP identifier are English.

🔑 The corrected test is about **where the name is observed**, not where it came
from: *is this name part of a payload a third party parses?* If yes → adapter
boundary. If it is a schema property, class, method or variable → English,
regardless of which Dutch standard defined the concept.

⚠️ **A property rename is a DATA migration, not a text edit.** OpenRegister's
MagicMapper discards undeclared properties, so renaming `x` to `y` makes every
stored `x` value invisible on existing installs. Each rename needs a repair
step. Measured shillinq surface on 2026-08-10: **30 Dutch-named schemas, 126
distinct Dutch property names (274 declarations), 119 of 788 lib/+src files.**

🔑 The test: *would an English-speaking developer with no Dutch context be unable to work here?* If the
term is domain vocabulary defined by a public standard, it is a term of art (like IBAN or GDPR). If it
is just Dutch for an ordinary concept, it is the violation.

### 2. A message box belongs to Portaliq, in the abstract

Portaliq owns citizen-facing portal capabilities as **abstractions**; a leaf app must not implement
its own. Same shape as [[public-forms-belong-to-portaliq-and-openregister]] and
[[integrations-not-leaves]] — the leaf **consumes** the capability, it does not own it.

So the correct split for pipelinq's Berichtenbox work is:
- the **message-box abstraction** (delivery, templates, fallback, audit) → **Portaliq**, English-named;
- a **Berichtenbox adapter** for the actual Logius/MijnOverheid system → an external adapter that may
  keep the product name;
- pipelinq **consumes** the abstraction.

⚠️ This is an architectural decision ⇒ it belongs in an **ADR** ([[architectural-decisions-belong-in-adrs]]),
not in a rename commit. **Measured surface at the time of the instruction (pipelinq `development`):**
7 `lib/` PHP files (`BerichtenboxService`, `BerichtenboxAdminController`, `BerichtenboxWebhookController`,
`BerichtenboxZaakStatusListener`, and `lib/Service/External/Berichtenbox/{BerichtenboxAdapterInterface,
BerichtenboxResult,LogBerichtenboxAdapter}`), 2 register fragments (`80-berichtenbox.json`,
`85-berichtenbox-templates.json`), 3 test files, 1 live openspec change dir, plus routes,
`Application.php` and ~8 collaborating services (`LogiusConnector`, `MailboxResolver`,
`EmailFallbackSender`, `TemplateRenderer`, `DeliveryAuditLogger`, `DispatchQueuedMessagesJob`,
`FallbackEmailJob`, `EncryptionService`). **102 org-wide hits.**

Note `lib/Service/External/Berichtenbox/` is **already an adapter boundary** — that part of the
structure is right; it is the *abstraction* above it that sits in the wrong repo.
