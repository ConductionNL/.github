---
name: three-copied-ssrf-guards-all-let-ipv4-mapped-ipv6-loopback-through
description: "dossiq had three drifted copies of its outbound-URL SSRF guard and all three passed https://[::ffff:127.0.0.1]/, 0.0.0.0/8 and ::; pin every copy's refusal cases before merging them into one guard"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

12 Oct 2026, L11 merged the checks in `ZgwRulesBase`, `NotificatieService` and `Ai/AiEndpointGuard` into `lib/Service/Outbound/OutboundUrlGuard` plus `HostResolver` (dossiq #3788). Writing the characterisation table first (38 addresses with range edges, 28 URLs) and running it on the old copies showed all three let IPv4-mapped IPv6 loopback, `0.0.0.0/8` and `::` through.

Drift between copies: only the AI copy blocked `fe80::/10` and pinned the connection to the inspected address (`CURLOPT_RESOLVE`); notification callbacks followed redirects (Guzzle default); the ZGW fetch allowed plain http. OpenRegister had closed the IPv4-mapped gap in May 2026 (#2007) but the copies never got it. The merged guard is at least as strict as the strictest copy; Ruben ruled on the three behaviour changes.

**How to apply:** for duplicated security guards, pin every refusal case of every copy in tests on the old code, then merge; a copied guard does not pick up later fixes.

Related: [[or-store-registry-ssrf-guard-use-local]]
