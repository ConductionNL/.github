---
name: a-new-openregister-contract-file-needs-its-copy-in-hydra-gates
description: "Gate-67 compares openregister's lib/Contract files with the published copies in ConductionNL/.github hydra-gates, so adding a contract file to openregister without adding its copy reds Hydra Gates on every openregister PR."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

29 Oct 2026: openregister #5038 (an unrelated read-marker fix) could not merge because its required Hydra Gates check failed on gate-67. Openregister had added `lib/Contract/EmailLinkReaderInterface.php` on 28 Oct, and nobody added the matching copy to the hydra-gates package in ConductionNL/.github. From then on every openregister PR was red on the same gate.
Fix: .github #873 added the one file; the gate's own checker passed with it locally; the openregister PR then merged development in and re-ran.
**How to apply:** a red gate-67 on a PR that does not touch lib/Contract is inherited; look for a recent contract file without a hydra-gates copy. Any PR that adds or changes a file under openregister lib/Contract needs a paired .github PR.

Related: [[hydra-gates-vendored-contract-shadows-the-real-one]] [[maintainability-refactors-broke-the-published-openregister-contract]]
