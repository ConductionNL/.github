---
name: filinq-signer-identity-e2e-needs-two-instance-changes
description: "filinq's signer-identity e2e runs its own mock OIDC server whose back-channel needs an imported cert and allow_local_remote_servers; the classifier refuses both, so Ruben must run them, else two scenarios report skipped"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

2026-09-28. Spec `tests/e2e/spec-coverage/signer-identity-rails.spec.ts` starts a Node https mock OIDC server (key/cert in `tests/e2e/fixtures/mock-oidc/`). The server-side token exchange fails with Nextcloud `LocalServerException` unless:
- `occ security:certificates:import tests/e2e/fixtures/mock-oidc/test-cert.pem`
- `occ config:system:set allow_local_remote_servers --value=true --type=boolean`

The classifier refused both as "Security Weaken" even after Ruben's approval, then refused the test run.

**How to apply:** Ruben runs them himself (`!` prefix) or adds a permission rule; run with `FILINQ_E2E_OIDC_BACKCHANNEL=1 FILINQ_E2E_OIDC_BACKCHANNEL_HOST=host.docker.internal`; revert afterwards. Without the flag the two back-channel scenarios are skipped, not passed.
