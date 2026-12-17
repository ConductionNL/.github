---
name: openbuild-application-schema-slug-collision
description: "OpenBuild app-creation wizard fails ('required vacancyId/candidateName/email') when another app's 'Application' schema collides with OpenBuild's own by slug"
metadata:
  node_type: memory
  type: reference
  originSessionId: 78f43279-c7e3-4c1f-986c-92330e3f6ec2
  hub: or-gotchas
  visibility: public
---

🔥 OpenBuild's **Create-app wizard fails at `create-application` and rolls back** with:
`{"code":"wizard_rollback","failedAtStep":"create-application","message":"The required properties (vacancyId, candidateName, email) are missing..."}`

Root cause = the [[or-cross-app-schema-slug-collision]] defect. OpenBuild's `ApplicationCreationService` saves an **Application** object (the virtual app) into OpenRegister, resolving the schema **by slug `application`**. A DIFFERENT app on the instance (a recruitment/ATS demo) had imported a schema also slugged `Application` with `required: ["vacancyId","candidateName","email","status"]`. OR resolves schema-by-slug WITHOUT scoping to the register, so the OpenBuild app-object gets validated against the recruitment schema → missing required fields → 500 + rollback. Verified 2026-07-16: `SELECT id,slug,required FROM oc_openregister_schemas WHERE lower(slug)='application'` returned exactly ONE row (id 28, the recruitment one) — OpenBuild's own `application` schema was displaced/overwritten by the colliding import.

**Symptom is instance-wide and time-dependent**: the 29 apps that already existed were created BEFORE the recruitment schema appeared; every new create fails once the colliding slug exists. NOT an OpenBuild-code bug per se — it is OR schema resolution not scoping by register (same family as [[manifest-schema-ref-must-be-slug]] and the slug-collision reference). Fix belongs in OR (scope schema lookup to the register) and/or OpenBuild namespacing its own `application` schema slug.

**Workaround for a UI demo**: don't create a new app — open an EXISTING OpenBuild app and add/alter schemas, pages, menu items, dashboards on its `development` version through the editor. The per-version sub-component editing is unaffected by the collision (it operates on the app's own per-version register, not the global `application` slug).
