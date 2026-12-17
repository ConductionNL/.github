---
name: a-grep-for-node-ids-misses-ids-declared-as-class-constants
description: "Two agents and I concluded OpenRegister had no send-email flow node because our grep for registered ids missed nodes whose id is a class constant (`TYPE = 'openregister.send-email'`)."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: 8adde707-0bfe-442f-9042-1e5673678793.md
  visibility: public
---

2026-09-28, dossiq flow-node review. One agent reported OpenRegister ships `send-email`, `send-notification`, `send-talk-message`, `user-task`, `portal-task`; a second agent said OR had no mail or notify node, and my own grep of node ids agreed with the second. Wrong: `SendEmailNode.php:52` declares `TYPE = 'openregister.send-email'` and `getId()` returns the constant, so a grep for `getId(): ... return 'openregister.'` literals never matches it. The registration listener (`FlowNodeRegistrationListener.php`) did register it.

Dossiq's own docblock had made the same mistake months earlier ("OR's nodes are all control-flow or data"), which is why dossiq grew 18 nodes of its own.

**How to apply:** to list what a registry contains, read the registration call site (the listener's `registerNode(...)` list) or run the registry, not a grep of one spelling of the id. When two agents disagree on an absence, the absence is the weaker claim: check how the present one found it.

Related: [[dossiq-flow-node-relocation]] [[the-instrument-answers-about-something-adjacent]]
