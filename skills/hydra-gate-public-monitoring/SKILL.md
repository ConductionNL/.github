---
name: hydra-gate-public-monitoring
description: Verify controllers with monitoring-shaped route names (`metrics`, `health`, `liveness`, `readiness`, `probe`) are annotated `#[PublicPage]` / `@PublicPage`. Without it, NC middleware defaults to admin-login-required and the route silently 401s/redirects to `/login` for the actual consumer (Prometheus scraper, kubelet, external uptime monitor). Gate-5 (route-auth) only verifies SOME annotation is present — this gate checks the right one is present for monitoring callers.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, monitoring, public-page, adr-005]
---

## Purpose

Prometheus-style `/api/metrics` endpoints and Kubernetes liveness / readiness probes have a non-NC caller (Prometheus scraper, kubelet, external uptime monitor) that does not present a Nextcloud session. NC's `SecurityMiddleware` defaults every controller method to admin-login-required unless an explicit opt-out attribute is present.

Gate-5 (route-auth) verifies that ANY auth attribute is declared on every routed method — but it accepts `#[NoCSRFRequired]`, `#[NoAdminRequired]`, etc. equally. A `MetricsController::index()` decorated only with `#[NoCSRFRequired]` passes gate-5, then silently `302`s to `/login` when Prometheus scrapes it, because admin-login-required is still in force.

This gate fills the gap: when a route name matches a monitoring word, the method MUST carry `#[PublicPage]` / `@PublicPage` (or `#[NoAdminRequired]` ONLY if the deployment scopes the endpoint behind a network ACL with bearer-token auth).

## Check

```bash
# Find route entries whose `name` includes a monitoring keyword
grep -oE "['\"]\s*name['\"]\s*=>\s*['\"][a-zA-Z0-9_\\\\]*(metrics|health|liveness|readiness|probe)[a-zA-Z0-9_]*#[a-zA-Z0-9_]+['\"]" appinfo/routes.php \
    | grep -oE "[a-zA-Z0-9_\\\\]*(metrics|health|liveness|readiness|probe)[a-zA-Z0-9_]*#[a-zA-Z0-9_]+" | sort -u \
    | while IFS='#' read ctrl method; do
        # Capitalise → lib/Controller/<Cap>Controller.php
        ctrl_cap=$(echo "$ctrl" | awk '{print toupper(substr($0,1,1)) substr($0,2)}')
        # Find the method declaration line and check 20 lines above for the annotation
        path="lib/Controller/${ctrl_cap}Controller.php"
        method_line=$(grep -nE "^[[:space:]]*public function ${method}[[:space:]]*\(" "$path" | head -1 | cut -d: -f1)
        ann_start=$((method_line > 20 ? method_line - 20 : 1))
        sed -n "${ann_start},${method_line}p" "$path" | grep -qE '#\[PublicPage\]|@PublicPage\b' || echo "MISSING: $path:$method_line method=$method"
    done
```

Hits land in `/tmp/hydra-gate-public-monitoring.log` as `<path>:<line> method=<name> rule=monitoring-endpoint-missing-public-page`.

The gate runs through the shared provenance filter (`filter_preexisting_methods.py`) — pre-existing monitoring endpoints that already lacked `@PublicPage` on the base ref move to `.preexisting` (informational, not blocking).

## Fix action

For each missing annotation:

1. **Default — expose publicly with `#[PublicPage]`**:
   ```php
   #[PublicPage]
   #[NoCSRFRequired]
   public function index(): JSONResponse { ... }
   ```
2. **Alternative — only if the endpoint is behind a network ACL** (bearer-token auth, IP allowlist, internal-only DNS): `#[NoAdminRequired]` with a body-level auth check that doesn't require an NC session. Document the network constraint in the controller PHPDoc — otherwise reviewers will flag the IDOR risk via gate-7.

Re-run the gate to confirm green.

## Known pitfalls

- The route-name regex matches `metrics`, `health`, `liveness`, `readiness`, `probe` as substrings of the controller half. A route named `health#index` matches; `userhealth#stats` matches too (the "health" substring). This is intentional — most NC apps don't define non-monitoring routes containing these words, and the FP rate has been near-zero in spot checks. If a project legitimately uses `health` for non-monitoring meaning, the gate will need a per-app allowlist.
- `status` is deliberately NOT in the keyword list — too ambiguous (deployment status of a thing, user status, etc.).
- The gate respects ADR-020 scope: if the controller file is not in the PR diff, the method is not checked.

## Rationale

A monitoring endpoint that silently 401s is invisible until the monitoring system raises an alert about scrape failures — by which time the endpoint has been deployed and is misleading the scraper for hours. The gate catches the shape at PR-review time when it costs one annotation to fix vs. an incident.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when a monitoring endpoint lacks `#[PublicPage]`; per-finding detail is in `/tmp/hydra-gate-public-monitoring.log`. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.

Evals live in [evals/evals.json](evals/evals.json) — 3 scenarios (positive missing annotation / negative annotation present / provenance-filter carries pre-existing methods out of the blocking count) exercised by `/home/wilco/hydra/.claude/skills/hydra-gates/eval_runner.py`. Re-run via:

```bash
python3 .claude/skills/hydra-gates/eval_runner.py .claude/skills/hydra-gate-public-monitoring/evals/evals.json
```
