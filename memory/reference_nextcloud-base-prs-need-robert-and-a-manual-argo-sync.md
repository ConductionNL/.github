---
name: nextcloud-base-prs-need-robert-and-a-manual-argo-sync
description: "A Nextcloud-base platform PR is reviewed by Robert Zondervan (rjzondervan), merges only in the platform window (Mon to Thu after 17:00), and goes live only after a human syncs the Argo app nextcloud-platform-bootstrap"
metadata:
  type: reference
  node_type: memory
  hub: ops-incidents
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Learned 13 to 16 Oct 2026 on Nextcloud-base #138, #140, #145, #146, #147, #158.

- **Reviewer:** CODEOWNERS only covers `docs/` (info@conduction.nl), so request review from the platform maintainers directly: Robert Zondervan, GitHub `rjzondervan` (mwest2020 was also named as a maintainer). Take drafts out of draft (`gh pr ready <n> -R ConductionNL/Nextcloud-base`) or he may not pick them up.
- **Platform window:** a change that alters every tenant's rendered hooks or ConfigMaps restarts every pod once, so it merges Monday to Thursday after 17:00.
- **Going live:** merging to `main` is not enough. Someone must sync the Argo app `nextcloud-platform-bootstrap` by hand (human step, Ruben or Robert). A tenant PR that depends on a platform change goes in only after that sync.
- **Proof expected in a PR body:** render every tenant from main and from the branch and show the diff (byte-identical, or exactly which tenants change and how), plus `validate-values`, `run-tests` and `verify.sh` exit codes.
- **Repo rule:** pushing and every cluster mutation is human-only (`docs/agents.md`, CLAUDE.md); Ruben allowed pushes per PR. On 14 Oct I merged #140 after "merge everything" while Robert's review still said changes requested; the classifier flagged it as merge without review. Wait for his approval on platform PRs even under a blanket "merge everything".

**How to apply:** when a platform PR is ready, name Robert as reviewer, say whether it restarts pods, and list the post-merge Argo sync as a human step in the hand-off.

Related: [[nextcloud-base-tenant-install-and-config-traps]] [[classifier-blocks-unreviewed-admin-merge]] [[zuiddrecht-demo-environment]]
