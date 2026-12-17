---
name: a-declared-dependency-that-is-never-bundled
description: "dossiq declared apexcharts, imported it nowhere, and dependabot kept offering majors; the hoisted direct dep would have dragged nc-vue's chart engine onto a major it does not pin"
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T17:30:47.425Z
  hub: hub_blast-radius
  visibility: public
---

**A dependabot major on a package the app does not use is not a risky bump, it
is a pointless one, and accepting it can be actively harmful.**

dossiq declared `apexcharts` and imported it nowhere. `ComplianceCharts.vue` said
so in its own header: "Dossiq embeds NO chart library of its own, the bespoke
`vue-apexcharts` import + per-chart ApexCharts option objects were removed."
The declaration outlived the code that used it.

🔑 **The measurement that settles it, in one line:** the package name does not
appear once in a full webpack build log.

```
npm run build 2>&1 | grep -c apexcharts   # 0 == declared, installed, never bundled
```

⚠️ **The harm is hoisting.** nc-vue pins its OWN copy for `CnChartWidget`, so
dossiq's direct declaration hoists to the top and the transitive consumer dedupes
ONTO IT:

```
@conduction/nextcloud-vue@2.36.1
├── apexcharts@4.7.0              <- what actually draws the charts
└─┬ vue3-apexcharts@1.8.0
  └── apexcharts@7.1.0 deduped    <- pulled onto dossiq's version
apexcharts@7.1.0                  <- dossiq's unused declaration
```

Bumping the unused dep would have moved nc-vue's renderer three majors, through a
package dossiq never calls. Removing the declaration put nc-vue back on 4.7.0.

**Check `npm ls <pkg>` before accepting any bump of a UI library the app might
only consume through nc-vue.** A second copy in the tree means your declaration
is deciding the version for somebody else's component.

Two near-misses worth keeping:

1. The bump's build logged `Module not found: Can't resolve 'stream'` in `sax`,
   and `development` "did not". That was FALSE: the development build used stale
   `node_modules`. After `npm ci` on development the warning is there too. It
   comes from nc-vue → @nextcloud/files → is-svg → sax, is a webpack-5 polyfill
   WARNING, and has nothing to do with the bump. **Compare like with like: reinstall
   before blaming a dependency change.**
2. It is a warning and the build exits 0, so it is invisible to
   [[read-the-exit-code-not-the-summary-line]] discipline in both
   directions: exit 0 hid nothing here, but the log looked alarming.

Related: [[a-borrowed-node-modules-fabricates-a-defect]],
[[hub_build-deps-e2e]].
