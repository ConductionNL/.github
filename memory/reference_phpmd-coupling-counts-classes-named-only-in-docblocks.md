---
name: phpmd-coupling-counts-classes-named-only-in-docblocks
description: "PHPMD CouplingBetweenObjects counted `@throws InvalidArgumentException` docblock tags plus their `use` line; a keepiq lane got SiemSinkService under 13 by rewriting those tags as prose."
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-phpmd
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

keepiq #936 (SIEM connectors), 2026-10-03: phpmd reported coupling 13 on `SiemSinkService`. The lane split real logic into `SinkConnectorSettings` and `SiemSinkRequest`, and the last step under the limit was turning two `@throws InvalidArgumentException` tags into prose and dropping the `use` import. The calling `SiemService` kept `@throws \InvalidArgumentException` on the methods the controller catches, so phpstan's dead-catch check still had its declaration.

The same programme hit CBO 13 three more times (`LinkShareService` after a merge kept two guards, `Application` after OCM wiring, `SecretController`), each fixed by moving code to a registrar or a new class, not by suppression.

**How to apply:** when a class sits one over the coupling limit, check how many of its counted classes appear only in docblocks or imports. Removing a documentation-only reference is legitimate only if the type is still declared where a caller relies on it (phpstan reads `@throws`). Prefer extracting a collaborator when the coupling is real.

Related: [[a-new-static-helper-reddens-development-through-phpmd]]
