---
name: opensourcehealth-five-stars-is-structurally-unreachable
description: "The checker's opensourcehealth criterion cannot reach 5 stars for any app on @nextcloud/vue: axios caps freshness at 3, @nextcloud/vue's own tree caps activity at 3 (in practice 2), so the max mean is 21/5 = 4."
metadata:
  node_type: memory
  type: reference
  modified: 2026-11-15T00:00:00.000Z
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---
# opensourcehealth 5 stars is structurally unreachable (measured 15 Nov 2026, lane OSH)

Checker: `~/sig-lanes/scan/checker/scripts/open-source-health/check_open_source_health.py`. Overall = Python `round(mean)` of 5 aspects (vulnerabilities, freshness, activity, licence, management) over PRODUCTION deps of composer.lock `packages` + package-lock.json non-dev entries. `round(4.5) == 4` (banker's rounding), so 5 stars needs a sum of 23.

Caps every fleet app hits through `@nextcloud/vue` (all 18 apps except thematiq):
- **Freshness <= 3**: "none > 5 y behind" is broken by `asynckit@0.4.0` (axios -> form-data `^0.4.0`, latest 0.5.0, 9.5 y behind) and `agent-base@6` (axios -> https-proxy-agent `^5`). Not fixable without forcing versions outside the declared ranges.
- **Activity <= 3**: 21 packages inside @nextcloud/vue's own closure (ms, md5, delayed-stream, escape-html, webdav's helpers...) have not released in 5.5 y. Real value is 2: that closure alone is 34% "no release > 2 y" against the 26% band for 3.
- So the max is 5+3+3+5+5 = 21 -> 4.2 -> 4. Every app sits at 5/3/2/5/5 = 4.

Useful anyway: `npm update --package-lock-only` drops dossiq's freshness shares from 15/10/4.6% to 8/5.8/2% (d3-* got patch releases on 2026-11-03), but the star does not move. Removing app-level deps cannot help: anything outside the nc-vue tree is fresher than it, so removal pushes the share toward 34%.

Tools: `~/sig-lanes/osh/tools/oshdeps.py <clone>` (offenders with parent), `closure.py` (per direct dep exclusive closure). Related: [[the-instrument-answers-about-something-adjacent]].
