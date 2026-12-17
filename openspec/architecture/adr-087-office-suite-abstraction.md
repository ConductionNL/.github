# ADR-087: Office-Suite Divergence Is Brokered, Not Driven

## Status
Proposed

## Date
2026-08-15 (agent document-capability design)

## Context

ADR-075 settled **ownership**: DocuDesk owns document/PDF generation for the
fleet, through one published channel. It did not answer the question that
arrives the moment an app must *interact with an office suite* rather than
render a file itself: **does each suite get its own driver?**

Three suites are live in the fleet's deployment surface, and they are not
interchangeable:

- **Collabora Online** — LibreOffice-based, WOPI client, the incumbent
  Nextcloud Office engine. `Send_UNO_Command` / `Action_InsertText` over
  `postMessage` for in-session manipulation.
- **ONLYOFFICE**: Ascensio System SIA's suite. WOPI-capable, but `wopi.enable` is
  **false by default** (measured on `onlyoffice/documentserver:latest`, 2026-08-16:
  `/hosting/discovery` returns 404 until it is enabled). Its in-editor manipulation
  API is a plugin/connector model, not UNO.
- **Euro-Office**: ⚠️ **UNVERIFIED. Do not rely on this entry.** An earlier revision
  of this bullet described Euro-Office as *"the ONLYOFFICE fork announced 2026-03-27
  by a nine-company European consortium (IONOS, Nextcloud, Proton, XWiki,
  OpenProject, EuroStack, Soverin, Abilian, BTactic), GA 2026-06-09, now the engine
  behind Nextcloud Office"*, and attributed the WOPI-disabled default to it.

  That description was never verified against the product, and the WOPI finding was
  measured on **ONLYOFFICE**, not on Euro-Office. The consequence was concrete: the
  2026-08-16 portability work ran `onlyoffice/documentserver`, labelled it
  "Euro-Office / ONLYOFFICE" throughout, and cited **this ADR** as grounds for
  treating the two as one product. A claim introduced by an ADR cannot also serve as
  the evidence for a substitution made on its authority.

  Treat Euro-Office as an **unexercised portability target**. Whether it derives from
  ONLYOFFICE, relates to it, or is a separate product is not settled here, and
  nothing in the fleet has run it.
- **LibreOffice** — the desktop suite has **no server-side seam at all**; a
  document is a file over WebDAV. The Document Foundation's renewed
  LibreOffice Online line is a WOPI client like Collabora.

The naive response to that table is a `Service/Office/{Collabora,LibreOffice,
EuroOffice}Backend.php` triad. The sweep behind ADR-075 shows where that ends:
five different ways apps reached a PDF, none via a published contract. A
per-suite driver set is the same failure re-run one layer up — three code paths
to secure, three to keep current, and a fourth quietly added the first time a
tenant installs something else.

Two abstractions already exist that make most of the triad unnecessary:

1. **`OCP\Files\Conversion\IConversionManager`** (NC 31+). Collabora, ONLYOFFICE
   and Euro Office each register themselves as conversion providers. DocuDesk's
   `lib/Service/Conversion/OfficeAppBackend.php` already dispatches uniformly
   through it and falls through a declared cascade
   (OfficeApp → LibreOfficeHeadless → PhpWord → mPDF) when no provider claims
   the conversion. Nextcloud brokers the divergence; we do not.
2. **WOPI** — Microsoft's REST protocol (2012, spec v15.1 as of 2025-08), the
   only *editing-session* protocol more than one suite implements. Its complete
   surface is `CheckFileInfo`, `GetFile`, `PutFile`, `Lock` / `RefreshLock` /
   `Unlock` / `UnlockAndRelock`, and `PutRelativeFile`. Every mutating call
   carries a lock id and replaces the **whole file**. There is no delta, no
   cursor, and no streaming operation anywhere in it.

What genuinely does not abstract is the **live in-editor layer** — Collabora's
UNO commands versus ONLYOFFICE's plugin API. Nothing brokers that, and nothing
is likely to.

## Decision

1. **Format conversion brokers through `IConversionManager`.** No app writes a
   per-suite conversion driver for anything the conversion manager already
   routes. DocuDesk's existing `ConversionBackendInterface` cascade is the
   fleet's one implementation; other apps reach it through ADR-075's channel.

2. **Format manipulation is suite-independent.** ODF and OOXML are file formats,
   not products. Reading and writing them is one codec, shared, with no suite in
   the call path. An implementation that edits document XML in place inside the
   package — leaving untouched parts byte-identical — is preferred over one that
   parses and re-serialises, because re-serialisation silently drops comments,
   tracked changes and styles that no test asserts on.

3. **Editing sessions use WOPI and only WOPI.** Availability is capability-probed
   per instance, never assumed; when no WOPI host is reachable the capability
   resolves absent and the feature degrades **visibly** per ADR-075 §4. Note that
   ONLYOFFICE ships WOPI disabled (measured 2026-08-16), so "the app is installed"
   is not the probe. A successful `CheckFileInfo` is. This clause is the one part
   of the original Euro-Office bullet that survives, because it was measured; it was
   just measured on a different product from the one it named.

4. **Live in-editor streaming is a non-portable enhancement, never a
   requirement.** It may be built for a single suite (today: Collabora's
   `postMessage` / `Send_UNO_Command`). It MUST sit behind a capability probe,
   MUST be labelled suite-specific in its spec, and MUST NOT be the only path to
   any capability — every feature it offers must also be reachable through the
   suite-independent path in §1–§3. A feature that only works on Collabora is a
   lock-in we authored ourselves, which is the thing Euro-Office exists to
   escape.

5. **Banned outright**: a per-suite backend triad for anything
   `IConversionManager` or WOPI already brokers; a hard dependency on
   `richdocuments` (or any single suite's app id) in a leaf app; treating
   "an office app is installed" as proof its integration is enabled.

## Consequences

- One conversion path to secure. Document parsing and rendering is a classic
  attack surface and the fleet keeps exactly one of it, as ADR-075 intended.
- Adding a fourth suite is, for conversion, **no work** — it registers with
  `IConversionManager` and the cascade picks it up.
- Editing capability is *narrower* than the incumbent's. Collabora users could
  have had live agent editing; under §4 they still can, but only as a skin over
  a path that also works without them. That is a deliberate cost.
- `PutFile` replaces the whole file and honours no merge semantics, so any
  agent-facing editing capability must write a **new version** rather than
  overwrite, or it will silently clobber concurrent human edits.

## Known unknowns at HEAD (2026-08-15, revised 2026-08-16)

- **Euro-Office has never been run.** The suite table originally described it as an
  ONLYOFFICE fork; that was unverified and is now marked so. Every measurement in
  the 2026-08-16 portability programme (the WOPI 404→200 flip, the anchor
  round-trip, the chart render) was taken against `onlyoffice/documentserver`.
  **None of it transfers to Euro-Office** unless the products turn out to be
  related, which is exactly the thing that was assumed rather than checked.

  Three questions have to be answered against the real product before any
  Euro-Office claim is made: does it serve WOPI and at which paths; does it register
  with `IConversionManager` (so §1's "adding a suite is no work" holds); and does a
  save through it preserve content-hash anchors.

- **Anchor stability was measured on ONLYOFFICE only.** A `docx → odt → docx`
  round-trip through `onlyoffice/documentserver` on 2026-08-16 rewrote
  `word/document.xml` (1599 → 2590 bytes) and all five content-hash anchors resolved
  identically, ordinal included. `w14:paraId` was absent from both sides, so the
  original question below is still open for suites that do emit it.

- **Anchor stability is unverified** *(original entry, retained)*. OOXML's `w14:paraId` is the natural stable
  paragraph anchor and ODF has `xml:id`, but whether Collabora/LibreOffice
  preserves them across a save round-trip has not been measured. If they are
  regenerated on save, anchors computed before a human edits the document in
  Collabora are void, and any anchored-edit design needs content-hash anchors
  plus a re-anchoring pass. Measure before building on §2.
- **Headless WOPI identity is unresolved.** WOPI access tokens are per-file,
  per-user and short-lived, minted by the host when a user opens a file. There is
  no agent identity in the protocol. Whether a background job can obtain a
  file-scoped token on behalf of its initiating user — or whether it requires a
  service user with broad file access, which would be a privilege concentration
  worth its own ADR — is an open question, not a detail.

## Relation to other ADRs

- **Extends ADR-075** (document generation has one owner and one channel) to the
  suite-interaction layer ADR-075 did not cover. It does not modify ADR-075.
- **ADR-022** capability-registry consumption and **ADR-063** derive-don't-hand-write
  govern how any of this reaches an agent; this ADR is silent on tool shape.
- **ADR-031**: a WOPI client is a legitimate imperative external-integration
  service — it makes side-effecting calls across an instance boundary, owns no
  schema and no derived value.
