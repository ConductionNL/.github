---
name: throttle-measured-at-wrong-layer
description: "Measuring fleet brute-force protection took three passes; the first two were wrong in OPPOSITE directions. Counting `use`-imports as attributes overstated it; then counting controller `->throttle()` calls declared launchpad's WORKING service-level throttling decorative."
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-14T10:05:04.499Z
  hub: hub_ci-probe-design
  visibility: public
---

🔴🔥🔥🔥 **I nearly shipped a false security finding by measuring the control
at the wrong LAYER — and the wrong answer looked more rigorous than the right
one.**

Sweeping `#[PublicPage]` across 16 apps (223 endpoints), 2026-08-14:

- **Pass 1** — `grep -c "BruteForceProtection"` per file → **9 attributes**.
  It counted `use OCP\...\BruteForceProtection;` **imports**. Overstated.
- **Pass 2** — excluded imports (→ 6), then counted `->throttle()` calls in
  the *same file* to find "orphaned" attributes. Found
  `launchpad/PublicShareController`: **2 attributes, 0 throttle calls**, and I
  wrote it up as *decorative — a control that reads as present and does
  nothing*. It was a good story and it was **WRONG**.
  `PublicShareService` calls `IThrottler::registerAttempt()` directly (×3)
  plus `sleepDelayOrThrowOnMax()`. The throttling is real and implemented one
  layer DOWN — arguably better placed, since it records the attempt where the
  failure is known instead of relying on the response object.
- **Pass 3** — the right question is not *"does the controller call
  `throttle()`"* but **"is a failed attempt registered ANYWHERE on the
  path"**, which includes `IThrottler` used in a service.

🔑 **The mechanism is real, so the check FELT sound.**
`#[BruteForceProtection(action:)]` genuinely does nothing without either
`$response->throttle()` or a service-level `registerAttempt()`. I knew a true
fact about the framework, built a grep around it, and the grep was blind to
the second satisfying form. **A true premise does not make the instrument
complete.**

🔑 **Both wrong passes erred in OPPOSITE directions** — pass 1 said more
protection than existed, pass 2 said less. "My correction moved the number
down, so I'm being appropriately harsh" is not evidence of accuracy.

✅ **The real finding, measured properly:** ten of fifteen apps carrying
**~126 public endpoints have NO brute-force machinery at all** —
openconnector (40), openregister (23), shillinq (20), procest (14),
hermiq (12). Not that existing controls are fake; that most apps never had
one. Fixes: openregister#2484, doriath#232. ADR-081/082 → hydra#554.

⚠️ **A gate written against the pass-2 pattern would raise a false finding
against working code.** ADR-082 says so explicitly. See
[[a-gate-that-reads-prose-can-be-switched-off-by-apologising]] for
the mirror case.

⚠️ **`#[AnonRateLimit]` is a DIFFERENT, automatic mechanism** and needs no
handler cooperation. Rate limiting caps volume; brute-force protection makes
guessing expensive per source. Not substitutes — token-credential endpoints
want both.

🔑 **Tests that construct a controller directly PIN its constructor** — adding
`IThrottler` broke 2 openregister tests. Passing them proves DI consistency,
**not that the throttler fires**; that needs a behavioural 429 under a
deliberate overrun. Same shape as
[[test-doubles-pinned-to-a-signature-that-moved]].
