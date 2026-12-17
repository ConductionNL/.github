---
name: github-primary-codeberg-mirror
description: GitHub is PRIMARY for code, PRs and issues; since 2026-12-08 Codeberg (org Conduction) is a read-only MIRROR of it (Ruben reversed the no-Codeberg rule). Never develop or file issues on Codeberg.
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  visibility: public
---

# 🔴 GitHub primary, Codeberg mirror (since 2026-12-08)

**2026-12-08 Ruben (letterlijk):** "im going to reverse that rule and use codeberg as a mirror from now on. lets set that up". Reason: the EU Cloud Sovereignty Framework (CSF) rates repository/documentation hosting (SOV-4.5); a public EU mirror lifts it from SEAL-0 to SEAL-2 in the Common Ground Checker ([[commonground-checker-fork]]).

**How to apply now:** GitHub stays the only place to develop, open PRs and issues (`gh`, org `ConductionNL`). Codeberg `Conduction/<repo>` is a one-way mirror that follows GitHub; never push work there, never propose Codeberg issues. Link the mirror from README/publiccode.yml so the checker detects it. Private GitHub repos are NEVER mirrored publicly (2026-12-08: codeberg.org/Conduction/hydra was found PUBLIC while hydra is private on GitHub).

---

## History: the earlier rule (superseded 2026-12-08)

# GEEN CODEBERG. GitHub is de enige host.

**2026-08-22 user directive (letterlijk):** "ga op jacht naar codeberg verwijzingen, ook in je eigen geheugen en skills. we zijn van codeberg teruggestapt naar github. WE GEBRUIKEN GEEN CODEBERG MEER. en het is vreemd dat je codeberg issues voorstelt."

**Why:** de Codeberg-migratie (~2026-05-29, zie [[codeberg-migration]]) is teruggedraaid — directive 2026-07-17, uitgevoerd 2026-07-23 ([[github-primary-migration-2026-07-23]]). Geverifieerd 2026-08-22: **nul codeberg-remotes fleet-wide**; procest = `origin https://github.com/ConductionNL/procest.git` en verder niets. Codeberg is niet "mirror", het is wég.

**How to apply:**
- Code, PRs én **issues** → GitHub (`gh`), org `ConductionNL`. `--base development`.
- Stel **nooit** Codeberg/Gitea/Forgejo/`tea`/`forgejo-rest.sh` voor als optie in een AskUserQuestion of plan.
- **Uitzondering (Ruben, 2026-12-01): upstream bijdragen mag.** De regel gaat over waar Conduction zijn EIGEN code host. Een Codeberg-account om bij te dragen aan Forgejo zelf (codeberg.org/forgejo/forgejo) is toegestaan. Let op: Forgejo's AI Agreement verbiedt AI-geschreven code, issues, PR-tekst en commitberichten; een mens schrijft alles zelf (zie `~/memcap-work/forgejo-research/`).
- Een `codeberg.org`-URL die je in een repo tegenkomt is **stale data die gefixt moet worden**, geen bewijs dat de repo daar staat. Check `git remote -v`, niet `appinfo/info.xml`.
- Oudere memories die "Codeberg primary" of "sync beide remotes" zeggen zijn historie, geen instructie.

## 🔴 Root cause van mijn foute Codeberg-suggestie (gevonden 2026-08-22)

`hydra/.claude/skills/PLATFORM-POLICY.md` — "single source of truth for how ALL Hydra skills pick a git-hosting platform", gelezen door **54 skill-bestanden** — staat nog op de 2026-05-29-stand:

> | **1** *(Recommended)* | Codeberg / Gitea / Forgejo | `tea` | ConductionNL is migrating off GitHub onto the `Conduction` org on Codeberg. |
> | **2** | GitHub | `gh` | Former primary. |

en §5: *"Defaults can be sensible (**lead with Codeberg as Recommended**) but never silent."*

Dus elke skill die een host kiest krijgt nog steeds te horen dat Codeberg de aanbevolen keuze is. **Dat bestand omdraaien is de fix; alle andere codeberg-hits zijn losse tekst.** Zolang dat niet gebeurd is: negeer §1 en §5 van dat bestand.

## Omvang van de stale verwijzingen (geteld 2026-08-22)

| Waar | Aantal | Ernst |
|---|---|---|
| `*/appinfo/info.xml` — `<bugs>`, `<website>`, `<repository>`, `<screenshot>` | **23 apps** | 🔴 user-facing: gaat mee naar de NC app store; `<bugs>` wijst naar een dode issue-tracker, `<screenshot>` naar een dode image-URL |
| `hydra/.claude/skills/**` | 54 bestanden (PLATFORM-POLICY + per-skill `references/git-host.md`) | 🔴 stuurt agent-gedrag aan |
| `package.json` / `composer.json` repository-URLs | ~20 (m.n. `conduction-theme/*`) | 🟡 npm/packagist metadata |
| tracked files fleet-wide (12 repos) | 619 | 🟢 grotendeels archived openspec-changes = historie, laat staan |

Laat **archived openspec changes** met rust — dat is een verslag van wat er toen gebeurde.
