---
name: spdx-gate-checks-presence-not-value
description: gate-1 spdx-headers passes on a header that names the WRONG licence; only gate-28 license-triangle reads the value against composer.json
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-16T00:26:30.931Z
  hub: evergreen-refs
  visibility: public
---

Six new files in openbuild (2026-08-16) shipped `SPDX-License-Identifier: AGPL-3.0-or-later` and a matching `@license` tag in a repo whose `composer.json`, ADR-014 and every other file say **EUPL-1.2**. They came in from a template default.

🔑🔥 **`[gate-1] spdx-headers: PASS` on all six.** That gate asks whether a licence header EXISTS. It does not ask whether the licence is this app's licence. The gate that reads the value is **`[gate-28] license-triangle`** — "N file(s) with @license != composer.json".

Two consequences:

1. A green gate-1 is **not** evidence the licensing is right. If you are checking licence correctness, gate-28 is the instrument; gate-1 answers a different question.
2. 🔑 **gate-28 scans `lib/` only.** It named 3 files; there were **6** wrong, the other 3 under `tests/`. Fix all of them — the unscanned ones are wrong for the same reason and become the next PR's finding when the scope widens.

Conduction apps are **EUPL-1.2** (ADR-014). The house header form in openbuild is
`@license   EUPL-1.2 https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12`.
⚠️ Note this contradicts the older "no SPDX lines in PHP bodies" convention in [[spdx-in-docblock]] — openbuild carries BOTH the SPDX line and the `@license` tag and its REUSE check passes that way. Check what the repo in front of you actually does before normalising either direction.

Related: [[conduction-apps-eupl-license]] · [[spdx-in-docblock]]
