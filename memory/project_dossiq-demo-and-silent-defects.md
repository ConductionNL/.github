---
name: dossiq-demo-and-silent-defects
description: The 2026-09-03 dossiq demo work — a seeded caseload plus seven silent defects behind the empty screens, all merged to development.
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Asked for demo data on 2026-09-02/03; the data was the smaller half. **Merged to
`development`:** dossiq #1676 (`355d1ec5`), dossiq #1704 (`f46b7d85`),
.github #665. E2E green on development: **163 passed** on a clean install.

## The demo

`occ dossiq:demo:seed` ships 18 cases + 32 tasks in
`lib/Settings/demo_caseload_seed_data.json`. Dates are **relative day offsets**,
so buckets track real time. `--verify-only` reads the register back.
Mail: `.github` `mail` profile (GreenMail) + `occ mail:account:create`; steps are
in dossiq `DEVELOPMENT.md`.

## Seven silent defects found and fixed

1. **Slug not unique** → tasks written to a FOREIGN register.
   [[a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema]]
2. Same bug in the **annotations** reconciler → calculations merged onto another
   app's schema. One fix is not the class.
3. **Nothing installed the annotations on import** → on a FRESH instance
   `isTerminalStatus` never materialised. Caught only by the development PUSH
   run. [[repairing-the-box-by-hand-then-testing-on-it]]
4. **`_filters[x]` is inert** — 41 sites; "My Tasks" returned every user's tasks.
   [[the-filters-query-param-is-inert-in-useobjectstore]]
5. Alert widgets capped at 5 with overdue first → at-risk rows could never show.
6. Two panels counted closed cases (Overdue card read 8 against a list of 5).
7. The e2e suite leaked a permanent case per run (cases are archival-immutable).

## Still open, deliberately

- Spec DASH-001's `+3 today` / `avg 18 days` sub-labels and the SLA card need a
  dossiq KPI endpoint: `CnStatWidget` interpolates a caption ONLY in
  `endpointSource` mode.
- The Tasks index shows `case` as a raw uuid; `CnIndexPage` columns have no
  resolver, so it needs a `nextcloud-vue` change.
