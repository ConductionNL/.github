---
name: ci-phpstan-has-no-openregister-classes-so-instanceof-does-not-narrow
description: "CI's phpstan runs without OpenRegister on the path, so an instanceof check on an OR event class inside an if does not narrow and the method call fails as undefined while local phpstan with OR present is green"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

5 Oct 2026, integriq #2518: CI PHP Quality reported `Event::setModifiedData()` undefined at EndpointRoutingListener:112; local phpstan was 0. Fixed with the early-return narrowing that SubscriptionSigningDefaultListener already uses.

**How to apply:** in leaf apps narrow OR event types with an early `if (!($event instanceof X)) { return; }`, not inside an `if` block; a local phpstan pass with OpenRegister on the path is not proof.

Related: [[ci-phpunit-env-vs-deployed-container]]
