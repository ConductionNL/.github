---
name: scholiq-activation-and-fixes-2026-06-14
description: Scholiq app activated locally + dashboard/settings/notifications fixes + register-import + slug + seed-data fixes
metadata:
  node_type: memory
  type: project
  originSessionId: fecf0ec3-15e1-4607-bac8-4e6ccb9b2234
  hub: hub_programmes
  visibility: public
---

Scholiq (education LVS/LMS app) activated on local NC :8080 (2026-06-14) and given a multi-part fix pass. App version bumped 0.1.4→0.1.6.

**Activation**: scholiq lives at apps-extra/scholiq, requires NC33 but instance is NC32 → lowered info.xml min-version 33→32; added bind mount `../scholiq:/var/www/html/custom_apps/scholiq` to the ACTIVE compose file (see [[scholiq-env-and-or-gotchas]] — the running env uses `openregister/docker-compose.yml`, project `openregister`, NOT `.github/`).

**OpenSpec change** `fix-dashboards-settings-notifications` (in scholiq/openspec/changes/, conduction schema): proposal/specs(dashboard,nextcloud-app,scholiq-notifications)/design/tasks, valid + apply-ready. NOT committed/archived.

**Fixes done + browser-verified (admin/admin):**
1. Dashboard antipattern (triple "Dashboard" heading) → one role-aware `ScholiqDashboards.vue` (one CnDashboardPage), manifest page type:custom. ADR-009 §6 (role-aware = ONE switching component, not separate menus — user initially picked separate menus, I surfaced the ADR conflict, they chose ADR-compliant).
2. Role-aware dashboards: admin/teacher/student views + "Viewing as" switcher. Backend `DashboardRoleService` (resolves primaryRole from NC groups `scholiq-{role}` + admin) → PageController initial state → injected into `manifest.runtime.user.primaryRole` in main.js. FIXED latent bug: manifest had no `runtime` so ALL visibleIf role-gated menu items were hidden.
3. Icons → monochrome icon-* (dropped icon-category-*); 2 blank ones fixed (icon-dashboard→icon-home, icon-tasks→icon-files; verified each resolves via nextcloud-vue registerIcons set).
4. Settings split: register/AI/credential moved to NC Admin panel (wired existing AdminSettings.php + Sections/SettingsSection.php into info.xml <settings>); per-user "User settings" dialog (App.vue #user-settings slot) → new `ScholiqNotificationSettings.vue` consuming OR `/api/notification-preferences` (real opt-out). Notifications stay DECLARATIVE (no INotifier; OR owns dispatch+render) — added AttendanceFlag.flagRaised rule.
5. Register import + slug + seed (the big pre-existing blocker) — see [[scholiq-env-and-or-gotchas]].

51 unit tests pass (+ added DashboardRoleServiceTest). PENDING: commit (user's repo rule = no Co-Authored-By), "Active enrolments" KPI shows 0 (enrolment lifecycle defaults pending, "active" needs an engine transition, not seedable).
