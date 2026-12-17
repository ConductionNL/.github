---
name: object-actions-belong-in-openregister
description: "Ruben 21 Oct 2026: macros, small actions, nodes, flows and scripts must be specced and built generically in OpenRegister; running an action on an object (e.g. publishing a case) is general functionality, not app-custom code"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

"Macro's, small actions, nodes, flows or scripts are something that we need to work out, spec and build in OpenRegister. Being able to run an action on an object (be it publishing on cases) seems like a general functionality that should be generally supported instead of custom." (Ruben, 21 Oct 2026)

**Why:** every app had grown its own "do X to this record" endpoints (dossiq woo-publish and case acts, pipelinq handoffs, learniq publish/sign), next to OpenRegister's Flow engine and object actions.

**How to apply:** a new per-app action endpoint is a smell. Declare actions on the schema in OpenRegister (inputs, permission rule, steps from built-in or app-contributed nodes, audit, run history) and let nc-vue render them generically; migrate app-specific action endpoints onto it, named by what they do. Spec first (openspec change in openregister, lane OR-ACTIONS 21 Oct), Ruben decides, then build. Related: [[procedures-are-configuration-code-is-generic]], [[pages-are-manifest-config-over-abstract-widgets]].
