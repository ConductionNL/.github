---
name: a-license-override-that-was-true-once-is-now-a-lie
description: "apexcharts left MIT at 6.0.0; openregister's .license-overrides.json still claimed \"License is MIT, checker misreads it\", so the licence gate reported green on a non-OSS dependency."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-31T13:32:13.916Z
  hub: hub_release-and-branch-protection
  visibility: public
---

openregister declares `apexcharts: ^7.0.0` and locks **7.0.0**, while
`.license-overrides.json` said:

> `"apexcharts": "License is MIT — license-checker misreads logo URL as custom license"`

🔴 **THAT OVERRIDE WAS TRUE WHEN WRITTEN AND IS FALSE NOW.** apexcharts left
MIT at **6.0.0** — not 7.0.0:

| version | licence |
| --- | --- |
| 4.7.0, 5.0.0 | `MIT` |
| 6.0.0, 7.0.0 | `SEE LICENSE IN LICENSE` (dual, USD 2M revenue ceiling) |

So the checker was **right** and the override suppressed a true finding. The
gate reported green on a dependency that is not open source, for however long
the version had been past 5.x.

🔑 **A licence override has an expiry nobody sets.** "The checker misreads
this" is a claim about a *specific version*; the dependency moves and the
sentence silently becomes a lie while still reading as diligence. When an
override says the checker is wrong, verify against the CURRENT locked version,
not the one it was written for. Same shape as
[[a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction]].

Resolved 2026-08-31 (openregister #3220) by making the text honest rather than
removing the dependency: Conduction confirmed it is below USD 2M and so
qualifies under apexcharts' Community License, so the override now records a
**dated, attributed acceptance** instead of claiming MIT.

⚠️ **Open question recorded in that note, not decided:** the Community License
binds the organisation **USING** the software, not only the one shipping it,
and these apps are distributed via the Nextcloud App Store. An installing
tenant above USD 2M (any Dutch municipality) would need its own commercial
licence. "We qualify" and "our users qualify" are different questions.

Fleet state: only openregister (7.0.0, override) and dossiq (4.7.0, MIT, no
override) use apexcharts. dossiq's bump to 7 was closed on these grounds
(dossiq#1527). **apexcharts 5.x is the last MIT release.**
