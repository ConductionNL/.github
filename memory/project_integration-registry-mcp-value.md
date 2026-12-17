---
name: integration-registry-mcp-value
description: "The strategic value of OpenRegister's integration registry (ADR-019) is MCP-enablement — it gives AI-agent access to NC apps that lack native MCP tools"
metadata:
  node_type: memory
  type: project
  originSessionId: c0de378c-c133-476c-a2d7-7c3f8e7000f4
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

OpenRegister's integration registry (ADR-019) "leaves" tier model culminates in **Tier 4 = MCP-enablement as added value**.

**The value proposition**: NC apps like Deck, Forms, Maps, Cospend, Polls, TimeManager, Collectives, Photos, Bookmarks don't ship their own MCP servers/tools. By linking them through OpenRegister's integration registry (link table + service + controller + provider per leaf), an AI agent can discover/query/create in those apps via OpenRegister's MCP surface. **Apps that were MCP-invisible become MCP-addressable for free.**

**Why:** this is the explicit "added value" framing the user wants — the registry isn't just sidebar tabs + dashboard widgets, it's an MCP-enablement layer for the whole NC ecosystem. Documentation (openregister.conduction.nl/docs/Integrations/) must LEAD with this, not bury it.

**How to apply:** when documenting or pitching the integration registry, frame Tier 4 around MCP-enablement first. The tier model: Tier 0 (backend + UI mounts) → Tier 1 (bug-free) → Tier 2 (link table + service + controller + picker + create) → Tier 3 (cross-cutting: OCS capabilities, MCP discovery, pagination contract) → Tier 4 (documented + the MCP added-value story). The MCP discovery surface (Phase J-B) is the load-bearing mechanism; see [[integration-registry-end-to-end]] for the ADR-019 chain.

As of 2026-05-25: all 19 leaves (11 partials + 8 stubs) reached Tier 2; Tier 3 cross-cutting + Tier 4 docs in progress. Per-leaf migration versions ran 20260524100000–20260525240000.
