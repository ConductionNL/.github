---
name: hydra-gate-walkthrough-flows-stop
description: Detect an app that ships a `type:"flows"` page whose getting-started walkthrough never points at it, and a tour stop that points at flows but can only be passed by creating one. Measured 2026-08-27 across the 20 fleet manifests — 19 apps declared a walkthrough, 12 shipped a flows page, and exactly ONE tour mentioned flows at all, so the automation surface was discoverable only to someone who already knew it was there. Gate-70 in run-hydra-gates.sh. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, walkthrough, flows, onboarding, ux]
---

## Purpose

An app's Flows page is where its automation is read and edited — the deadline
that warns before it passes, the confirmation that goes out on submission.
Nothing in the app announces it. If the getting-started tour never names it,
the surface is reachable only by someone who already knows it is there, which
is operationally the same as a feature that shipped and was never found.

**Measured 2026-08-27 across all 20 fleet manifests:**

| | count |
|---|---|
| apps declaring a `walkthrough` | 19 |
| apps shipping a `type:"flows"` page | 12 |
| tours mentioning flows at all | **1** |

## The two rules

### `missing-flows-stop`

A `type:"flows"` page exists and no step in the tour targets it. A step counts
as targeting flows when any of these hold:

- `target.kind == "nav-item"` and `target.ref` is a menu entry whose `route`
  names the flows page;
- `target.kind == "page"` and `target.ref` is the flows page id;
- `advanceOn.type == "route-match"` and `advanceOn.route` is the flows page id.

Resolving the **menu** id matters: a tour step addresses a nav item by menu id,
not by page id, so a gate that only compared page ids would miss every
correctly-authored stop and flag the whole fleet.

### `forcing-flows-stop`

A step *does* target flows but advances only on `object-created` and does not
set `allowManualNext`. That converts "here is where flows live" into "build a
flow before you may continue".

This rule is not decoration. A tour that cannot be finished is worse than one
that stays quiet: the user never reaches the end, so they never see the steps
*after* the one they are stuck on. Both rules exist because the failure has two
directions and fixing one by overshooting into the other is a real temptation.

## Not applicable is not a pass

When the app ships no flows page, or declares no walkthrough, the gate reports
**NOT APPLICABLE** rather than PASS. Zero findings there means there was
nothing to judge — not that a tour covers a flows page.

The checker therefore reports an `applicable` COUNT alongside its findings
(written to `<log>.applicable`), and the runner branches on that count rather
than inferring coverage from silence. Without it, an app that later *drops* its
flows page would keep a green gate-70 for ever, and the fleet's
"gates that ran" accounting would be inflated by gates that inspected nothing.

## The canonical fix

A view-only stop, inserted before the tour's closing `done` step:

```json
{
  "id": "see-flows",
  "sinceVersion": "<the bumped manifest.version>",
  "placement": "right",
  "optional": true,
  "allowManualNext": true,
  "title": "Where the automation lives",
  "body": "Flows are what happens without anyone clicking: a reminder before a deadline passes, a confirmation sent on submission. This is where you read and edit them — nothing to build now.",
  "task": "Open Flows in the menu",
  "target": { "kind": "nav-item", "ref": "FlowsMenu" },
  "advanceOn": { "type": "route-match", "route": "Flows" }
}
```

**Bump `manifest.version` in the same change.** `sinceVersion` is compared
against it (`useWalkthrough.composeSteps`), and a returning user's recorded
seen-version equals the *old* manifest version — so without the bump the tour
composes without the new step, silently, for everyone who already finished it.

**Translate the three new strings.** They are user-facing. Note that most apps'
`tests/l10n/check-l10n.js` does **not** scan `src/manifest.json`, so it will
report OK for strings that exist in no catalogue — the gate passes because it
does not look, not because they are covered.

## Running it

```bash
python3 hydra-gates/scripts/lib/check_walkthrough_flows_stop.py <log> src/manifest.json
```

Exit status is reserved for crashes, so a caller can tell "no findings" from
"the checker never ran". Findings go to the log, one `<file>:<pointer>
rule=<rule> …` line each.
