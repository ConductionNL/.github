---
name: zuiddrecht-pixel-programme
description: Zuiddrecht demo municipality, pixel-perfect match of Nextcloud apps + portaliq to the design boards; resume point and open drafts
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
Started 05 Oct 2026. Ruben's goal: the Zuiddrecht demo municipality (thematiq set + portaliq + workplace apps), matched pixel-perfectly to the design boards. The only allowed difference is Nextcloud's full-width top bar, and every change must be optional ("old style" stays).
The new board is https://claude.ai/artifact/RGoQb1XzZhEyxSJDqF1fhR; decided deviations get written back into it.

**Resume from** `~/memcap-work/zuiddrecht/STATE.md` (tail). 07 Oct: every open PR was verified locally and MERGED (nextcloud-vue #1347/#1348 released; thematiq #1144/#1145; portaliq #1258 + dossiq #3320; learniq #1773/#1779; launchpad #801; pipelinq #2202; decidiq #1623). Next round: apps adopt the #1348 opt-ins (header emblem, headerButtons, breadcrumb currentField, stacked stats, calendar controls), and the :8080 mounts move back to development.

**Why:** Ruben said styling first; heavy verification runs once at the end ([[styling-before-technical-verification]]).

**How to apply:** start by merging development into #1347, then run one full verification pass and merge. Decisions on record: Settings becomes Advanced everywhere, with Reports inside (ADR-112/114 amended, gates 104/107 updated); Mijn dossiers is now Mijn zaken; Bezwaar/Klacht live on the case page; learniq Report a concern sits on the pupil page and the pupil dashboard. See also [[board-render-harness-swaps-every-blob-for-the-emblem]].

More decisions on record (4 to 7 Oct 2026): the decision system is decidiq; the simple app structure is the default and `occ config:app:set <app> menu_structure --value=full` brings the old menu back; "Due this week" stays today plus six days; the workplace top bar has no stripe (the stripe sits on the login card only, reversing the 5 Oct choice), shows no logo or app name, and shows name and role next to the avatar; launchpad template precedence "yes, as built" and personal dashboards "warn only"; the employee landing page is launchpad "Mijn werkdag" ([[launchpad-is-the-landing-page-not-the-nextcloud-dashboard]]); a removed menu entry stays reachable ([[a-route-removed-from-a-menu-must-stay-reachable-elsewhere]]). Throwaway test instance :8097 (containers zdlp-nc and zdlp-db, admin password in `~/memcap-work/zuiddrecht/lp-live/.dbpw`), demo site `http://localhost:8097/index.php/apps/portaliq/site?portal=zuiddrecht`; who may switch the shared lp-live clones is governed by `lp-live/CLONE-LOCK.md` (two lanes still collided on it twice).
