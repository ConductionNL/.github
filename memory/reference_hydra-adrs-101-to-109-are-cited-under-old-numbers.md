---
name: hydra-adrs-101-to-109-are-cited-under-old-numbers
description: "Hydra ADRs 101 to 109 were renumbered on 26 Aug 2026 from doubly claimed numbers and old citations were never rewritten, so ADR-041, 049, 050, 051, 076, 081 or 084 in a gate, spec or comment may mean another ADR"
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  harvested_from: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

Two ADRs shared each of these numbers until 26 Aug 2026. One kept the number, the other moved:

| Cited as | May mean | Topic of the moved ADR |
|---|---|---|
| ADR-041 | ADR-101 | universal in-app editing |
| ADR-049 | ADR-102 or ADR-103 | config fail-mode; virtual schemas |
| ADR-050 | ADR-104 | spectr market intelligence |
| ADR-051 | ADR-105 | controller exception translation |
| ADR-076 | ADR-106 | request lifecycle work placement |
| ADR-081 | ADR-107 or ADR-108 | money and effort ownership; public surface placement |
| ADR-084 | ADR-109 | public portal shared runtime |

Known wrong citations: gate-59's "ADR-076 rule 3" means ADR-106; "ADR-081" in ADR-082, 086 and 091 means ADR-108; "ADR-084" in ADR-085, 086 and 046 means ADR-109. Two more moves outside that batch: ADR-038 still calls itself ADR-037, and "ADR-099 Decision 2" in stackiq#743 means ADR-100.

Decide by topic, not by number: open both files and see which one has the cited rule. The renumbered files carry a banner, but the citations do not.

Related: [[hydra-adrs-compacted-into-fifteen-thematic-adrs]]
