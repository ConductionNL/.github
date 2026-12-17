---
name: anonymiq-is-a-standalone-python-service
description: "anonymiq is a standalone Python FastAPI service (Helm + Argo CD, uv/pytest/ruff/mypy), not a Nextcloud app or ExApp; its repo has GitHub Actions disabled, no Makefile and no openspec-sync, and auth changes must follow openregister sending credentials"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Facts from 2026-10-06/07 (anonymiq #17, #19, #20):
- FastAPI service deployed with Helm and Argo CD; no `appinfo/info.xml`, so not an ExApp. Tooling: `uv sync`, `uv run pytest`, `uv run ruff check`, `uv run mypy src`. No Makefile, so `make check-strict` does not exist. It had no `openspec/` until #17.
- GitHub Actions is **disabled** on the repo (`actions/permissions` enabled:false; last non-Dependabot run 2026-07-12), so PRs get no CI. Its workflows pointed at a nonexistent `python run_tests.py`. Fixing that path would have re-enabled pushing `mwest2020/openanonymiser:dev` from every green feature branch (staging pulls `:dev` with `pullPolicy: Always`); that is now opt-in via repo variable `PUBLISH_FEATURE_IMAGES=true`.
- Callers in openregister: `EntityRecognitionHandler::sendOpenAnonymiserRequest` (raw curl to `/api/v1/analyze`, setting `openAnonymiserApiEndpoint`) and `AnonymisationBackendService::requestOpenAnonymiser` (via AppAPI). Neither sent credentials before openregister #4412.
- Order: openregister #4412 (send credentials) must be in a release instances run and the credential set BEFORE anonymiq #20 (require auth on text routes) merges, or redaction fails.

Related: a private note

**2026-10-29:**
- GitHub Actions is now ENABLED (Ruben).
- The repo has no secrets, so the Docker Hub pushes (`mwest2020/openanonymiser`) always failed, and deploy-production never deployed anything.
- `main` lags `development`, so PRs go to development.
- Decided: production deploys only on a v* tag after CI + Trivy (#31), images move to GHCR (`ghcr.io/conductionnl/anonymiq`), and development is synced to main afterwards.
