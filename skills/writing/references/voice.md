# The Conduction voice

```
VOICE-VERSION: 2.0.0
```

**This file is canonical.** The published page at
https://identity.conduction.nl/identity/voice.html is the human-readable mirror of
it. When they disagree, this file wins and the drift is a finding.

Applies to every Conduction surface without exception: websites, blogs, product
pages, documentation, tutorials, in-app walkthroughs, user-facing strings in code,
release notes, app-store descriptions.

---

## SMB-direct. Concrete. Short.

Subject is a person, not a system. Verb is an action, not existence. One claim per
sentence. Under 16 words.

That is the whole voice in four lines. Everything below is how to get there.

---

## The eight rules

Keep these in your head. They are checkable, and the sweep checks them.

### 1 · Subject is a person, not a system

*"You"* and *"we"* beat *"the Solution"* and *"the system"* every time. Even when the
system does the work, write from the user.

| Not this | This |
|---|---|
| "The Solution supports the saving of search queries." | "Save your searches and use them again later." |
| "The system must store all withdrawals." | "Every withdrawal is recorded." |

### 2 · Verb is an action, not existence

*"Generate"* beats *"has the capability to generate"*. *"Export"* beats *"offers
export functionality"*. Active voice, no nominalisation.

### 3 · Result before motivation

User stories open *"As X I want Y so that Z"*. Flip it: *"Y, so that Z."* Or just
*"Y. Z."*

### 4 · Under 16 words

If a sentence runs past 16, split it. Two short sentences read faster than one long
one, and each claim becomes individually verifiable.

Note the interaction with the fragment rule in [ai-tells.md](ai-tells.md) §2. Short
is the target. **Three short lines in a row is not.** Vary the length around the
target, do not flatten to it.

### 5 · Jargon needs context

WOO coordinator? Fine, explain it on first use. SAML? Fine in a tech context.
*Chain collaboration*? Never.

### 6 · Abbreviations full on first use, short after

*"Wet open overheid (Woo)"* on first mention. Just *"Woo"* after. Do not make readers
google.

### 7 · One claim per sentence

Marketing strings with several claims (*"fast, scalable, secure and reliable"*) get
skipped. One claim, one sentence. The reader verifies each claim separately.

### 8 · No em-dashes. No Title Case.

Em-dashes (`—`) and double-dashes (`--`) are AI tells. Replace with a period, a
comma, or a colon. Sentence case in headings, never Title Case. En-dashes (`–`) only
for numeric ranges.

---

## Banned words

Each of these signals a sentence hiding behind generic language. Strike the word and
see whether the sentence still works. If it does, the word was noise.

`digital transformation` · `chain collaboration` · `valuable insights` ·
`future-proof` · `state-of-the-art` · `platform that…` · `solution` · `synergy` ·
`proactive thinking` · `kernel`

**Exception, "solution".** Fine in customer-side translations of *solution*, never as
a generic placeholder for our product. We have **apps** and **solutions**, never
*"the Solution"*.

**Replace, "kernel" becomes "workspace".** Kernel reads as tech jargon (operating
system kernel, Linux kernel) and shuts SMB decision-makers out. Nextcloud calls
itself a **workspace**, and we quote that. *"Six apps, one workspace, all open
source"* instead of *"six apps, one kernel"*. In API names we keep `slot="apex"` for
the centre element, same convention as `cn-domain-tree`.

The longer filler and pretension lists live in [ai-tells.md](ai-tells.md) §3. This
list is the marketing-noise subset, and it is the one that turns up in tenders.

---

## Three registers · which one we use, and the two we do not

### Register A · the procurement voice

> "The Solution supports the saving of search queries."

Depersonalised, legally safe, built for tender documents. Subject is always *"the
Solution"*, never a person. Reads like a specification, not a product.

**Use it?** No. Reserved for documentation and detailed feature lists on app-detail
pages.

### Register B · the requirements voice

> "The system must store all withdrawals."

Functional requirements, imperative, testable. Subject is *"the system"*. One step
deeper into robot territory than register A, and twice as anonymous.

**Use it?** No. Focuses on what the system *does*, not on what the user *achieves*.

### Register C · the user-story voice

> "As a user I want to save my searches, so I can use them again later."

A real person, a concrete goal, a motivation. Drop *"As a user"* and it lands exactly
on the Conduction tone.

**Use it?** Yes, rewritten shorter. Address the reader directly.

---

## Rewrite recipes

| Tender or requirement source | Conduction |
|---|---|
| "The Solution supports the saving of search queries." | "Save your searches and use them again later." |
| "The Solution has one central admin environment in which authorisations can be managed." | "Manage all authorisations in one place." |
| "The Solution supports Single Sign On (SSO) authentication based on ADFS and SAML 2.0." | "Log in with your existing account via SSO (ADFS, SAML 2.0)." |
| "The system must provide a digital intake facility through which requests can be submitted." | "Let people sign up digitally, no paperwork." |
| "The system must permanently archive historical annual accounts." | "Annual accounts are archived automatically, findable forever." |
| "The Solution offers document-creation functionality to create documents and emails from templates." | "Generate documents and emails from templates, instantly, no plug-in." |
| "State-of-the-art platform that accelerates digital transformation." | "Twelve apps that run on your Nextcloud in two minutes." |
| "Book a demo for a personal conversation." | "Request a demo from a partner." |
| "Fully NLDS-compliant and future-proof." | "Open source. Free. GDPR-compliant by default." |
| "Our WOO app for municipalities." | "Our WOO solution, built on OpenCatalogi and OpenConnector." |
| "Synergistic chain collaboration for valuable insights." | Delete it. Start over with one concrete claim. |

---

## Product pages · write for the business owner

### A · Their vocabulary, not ours

The reader runs a business with 10 to 500 people and has never heard of OpenRegister.
Platform internals stay out of body copy: `OpenRegister`, `OpenBuild`, `Hermiq`,
`schema`, `register`, `delta`, `layer`, `manifest`, `MCP`, `CalDAV`, `endpoint`,
`JSON`, `leaf`, `token`.

A platform name is allowed in exactly one place: the CTA label that links to that
app's page.

**Test:** could your accountant's office manager read it without asking?

### B · Every example proves added value

A capability is not an example. Three beats, in order:

1. **today**, what they do by hand
2. **instead**, what happens now
3. **so**, what it saves

If you cannot name the gain, you described a mechanism. Pick scenes from their day:
back in the car after a client visit, the VAT return on the last Friday of the
quarter, the certificate that expires while nobody looks.

### C · Ground every scene in shipped functionality

A scene is a promise. If the feature is spec-only, the example belongs in the spec,
not on the page.

Card eyebrows are verbs for the reader (*Automate*, *Make it yours*, *Talk to it*),
never product names.

Fixed CTA pair: *"Install from the Nextcloud app store"* and *"Request a demo from a
partner"*.

| We say (wrong) | They read (right) |
|---|---|
| "Clients are typed OpenRegister schemas with an audit trail." | "Every change is logged, so you always know who did what." |
| "Changes are stored as a delta over the shipped manifest." | "Your changes stay with every update." |
| "Two-way CardDAV sync with Nextcloud Contacts." | "Change a number in the CRM and it is right on your phone." |
| "Every action is exposed as an MCP tool with scope × reach grants." | "Every action can be handed to an assistant, and you decide per assistant what it may do." |
| "Accepting a quote starts a flow." | "The moment the quote is accepted, the project exists and the kick-off task is on the right desk. The discount over ten percent waits for your approval." |

---

## Language

English is the default. Dutch on explicit request, or for clearly Dutch-only
surfaces. **Never mix the two inside one piece.**

Dutch-specific filler and transition rules live in [ai-tells.md](ai-tells.md) §3b and
§4b. Run those only for Dutch output.

Dutch heading capitalisation follows the same sentence-case rule as English.
