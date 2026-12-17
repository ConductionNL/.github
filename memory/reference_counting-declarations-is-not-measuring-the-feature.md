---
name: counting-declarations-is-not-measuring-the-feature
description: "\"0 of 20 apps declare `support`\" read as a fleet-wide gap; the block is default-ON, so every app already shipped the feature and the survey was counting overrides."
metadata:
  node_type: memory
  type: reference
  originSessionId: 6d0fe027-52f8-4c66-9774-c7e3909eb1f5
  modified: 2026-08-28T09:10:05.998Z
  hub: hub_ci-probe-design
  visibility: public
---

**A CONFIG BLOCK THAT DEFAULTS ON MAKES "NOBODY DECLARES IT" LOOK LIKE "NOBODY HAS IT".**

Surveying the fleet for the donor/support modal, every one of 20 apps came back `-`. Written up as
stated, that is a 20-app hole and a programme to fill it. It is the opposite of the truth. From the
manifest schema's own description of `support`:

> Omitting the block keeps the **default-on** behaviour with the shell's own copy, so an app only
> declares what it wants to override.

`CnAppRoot` mounts `CnSupportDialog` on first open and suppresses it only when
`manifest.support.enabled === false`. **Every app already shows the note.** The only reason to
declare the block is to override the copy — a content choice, not compliance.

**The check that catches this:** before reporting a capability as missing fleet-wide, read the
schema's `description` and `default` for that key, and find the component that consumes it. A key
whose absence means "use the default" cannot be surveyed by presence.

A gate built on the wrong reading would have demanded 20 redundant declarations and changed nothing
a user sees — the shape of [[a-verification-step-that-only-warns-is-not-a-check]] in reverse: a rule that manufactures work while
measuring nothing.

**Also caught:** the same survey's first pass grepped for `donor`/`sponsor`, which the schema calls
`support` — 0 hits for a concept that exists under another name. Confirm the key from the schema's
`properties` list before grepping for it. Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]], [[a-sweep-over-empty-directories-reports-clean]].
