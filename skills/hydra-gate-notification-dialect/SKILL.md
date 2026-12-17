---
name: hydra-gate-notification-dialect
description: Guard the canonical x-openregister-notifications dialect (ADR-031). HARD-FAILS on the obsolete legacy notification dialect in lib/Settings/*register*.json; WARNS (non-blocking) on imperative object-notification dispatch in a leaf app. Invoked by the builder before push (Rule 0b), by the reviewer as a mandatory gate, and by the fixer during a retry. Mirrors the orchestrator's `notification-dialect` quality gate (gate-18).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, notification-dialect, adr-031]
---

## Purpose

OpenRegister owns the object-event notification engine. Apps declare *what to notify on* as schema metadata under the `x-openregister-notifications` key in `lib/Settings/{app}_register.json`; the OR `AnnotationNotifier` does the dispatch. ADR-031 ("Schema-declarative business logic over service classes") makes this the canonical path and documents the dialect.

Two failure modes this gate catches:

1. **Legacy dialect (gate-18 HARD FAIL).** Early notification work used an obsolete dialect — singular `channel`/`recipient`, `lifecycleEnter` / `trigger.calculated` triggers, `idempotencyKey`, `alsoDispatchLifecycle`, `@self.` recipient refs, and i18n-key string subjects. The canonical dialect uses plural `channels`/`recipients` **arrays**, `trigger.type`, structured recipient objects (`{ "kind": … }`), and a per-locale `subject` map. The legacy dialect is rejected by OR's importer and is the trap that bit **scholiq** during the fleet notification rollout (since-migrated 2026-05-26). This gate prevents regressions and catches any not-yet-migrated app.

2. **Imperative dispatch in a leaf app (gate-18 WARNING, non-blocking).** A leaf app that hand-rolls a `NotificationService` / `implements INotifier` / `createNotification()` + `->notify()` dispatcher for object-event notifications is re-implementing the engine instead of declaring a rule. ADR-031 says: declare `x-openregister-notifications`.

## What it checks

```bash
# Run via the shared runner (the gate is wired in as gate-18):
./scripts/run-hydra-gates.sh [--scope-to-diff] [app-dir]
# It emits:
#   [gate-18] notification-dialect: PASS | FAIL — <n> legacy token(s) …
#   [gate-18] notification-dialect: WARNING — <n> imperative-dispatch site(s) (advisory)
```

- **(a) Legacy dialect — HARD FAIL.** A JSON-parsing helper (`scripts/lib/check_notification_dialect.py`) walks every schema's `x-openregister-notifications` block and reports legacy tokens found *inside the block*. Detection is **block-scoped, not whole-file grep** — see "Why precision matters" below. One finding per `<file>: rule=<key> token=<token>`; detail in `/tmp/hydra-gate-notification-dialect.log`.
- **(b) Imperative dispatch — WARNING only.** Under `lib/`, a class named `*NotificationService`, `implements INotifier`, or `createNotification()` + `->notify()` in the same file. Advisory lines are written to `/tmp/hydra-gate-notification-dialect-warn.log` and printed to stdout, but **do NOT increment the failure counter** (gate-18 still PASSes). The **OpenRegister engine app is skipped entirely** for check (b) — detected by the presence of `lib/Service/Notification/AnnotationNotificationDispatcher.php`, which only the engine ships and which legitimately calls `IManager::notify()`.

## Why precision matters (block-scoped, not whole-file grep)

A naive whole-file grep for legacy tokens **false-positives on real apps** and a gate that false-positives gets disabled:

- `decidesk_register.json` carries `@self.governanceBody` inside `x-openregister-aggregations` filters (legitimate aggregation syntax) and a `"channel"` *property definition* on an unrelated `Notification` schema. Neither is the notification dialect. Whole-file grep flags both — verified 2026-05-26. The JSON helper scopes to the `x-openregister-notifications` block, so decidesk PASSes.
- That is why check (a) parses JSON and inspects only the notification rules, never the raw file text.

## Why (b) is a WARNING and not a FAIL

Imperative-dispatch detection is intentionally non-blocking because legitimate transitional and non-object-event dispatch exists in the fleet today, and a hard fail would false-positive:

- **Decidiq** ships `DecisionNotificationService` (mid-migration to the declarative engine per ADR-031's migration plan).
- **launchpad** ships `DashboardShareService` (share invites) + `Notification/Notifier.php` (`implements INotifier`) for non-object-event notifications.

Both legitimately PASS gate-18. The WARNING surfaces the site for reviewer attention without blocking the PR. Promote (b) to a hard fail only once the fleet's imperative dispatchers are migrated and a clean false-positive baseline exists (track as a Hydra issue).

## Fix action

For each (a) FAIL line (`<file>: rule=<key> token=<token>`):

1. Open the register file; find the rule under `x-openregister-notifications`.
2. Migrate the rule to the canonical dialect (ADR-031 "The `x-openregister-notifications` dialect (canonical)"):
   - `"channel": "email"` → `"channels": ["email"]`
   - `"recipient": "@self.owner"` / `@self.` → `"recipients": [ { "kind": "object-acl", "permission": "manage" } ]` (or `field`/`users`/`groups`/`relation`/`expression` as appropriate)
   - `trigger.lifecycleEnter` → `trigger: { "type": "transition", "action": "…" }`
   - `trigger.calculated` → `trigger: { "type": "calculatedChange", … }` (numeric only)
   - drop `idempotencyKey` / `alsoDispatchLifecycle` (engine handles dedupe + lifecycle)
   - i18n-key string `subject` → per-locale map `{ "nl": "…", "en": "…" }`
3. Re-run the gate. Worked example: `decidesk/lib/Settings/decidesk_register.json`.

For each (b) WARNING line: if the dispatcher handles **object-event** notifications (created/updated/transition/threshold/scheduled on an OR object), delete it and declare an `x-openregister-notifications` rule instead. If it handles a non-object event (share invites, mail replies), it is a legitimate seam per ADR-003 and the warning is informational only.

## Invocation

- **Builder** (Rule 0b wrapper, `images/builder/entrypoint.sh`) — runs mechanically before push; build cannot reach push with gate-18 red.
- **Reviewer / security reviewer** — mandatory first step via the `hydra-gates` skill wrapper.
- **Local / manual** — `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir.

## Related

- **ADR-031** — `openspec/architecture/adr-031-schema-declarative-business-logic.md`, "The `x-openregister-notifications` dialect (canonical)".
- **Engine spec** — openregister `openspec/specs/notificatie-engine/spec.md`.
- **Per-app rollout plan** — `hydra/openspec/fleet-notification-plan.md`.
- **Helper** — `scripts/lib/check_notification_dialect.py`.
- **Aggregate gate skill** — `hydra-gates` (gate-18 in the table).

## Sample output

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation. The FAIL line covers the hard violation (legacy-dialect token in `lib/Settings/*register*.json`); a non-blocking WARNING line covers the advisory imperative-dispatch case. Per-finding detail lives in `/tmp/hydra-gate-notification-dialect.log` (and `/tmp/hydra-gate-notification-dialect.warn.log` for the advisory hits) so the builder/reviewer can read line-by-line and apply Fix actions deterministically. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.
