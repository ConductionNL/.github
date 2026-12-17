---
name: no-mock-fixes-real-functionality
description: "Don't make failing tests pass by editing mocks/stubs; fix real functionality or assert real component behavior"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7db20e0b-d0dc-4a07-8a8c-f3e57370a49d
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

When a test fails, do NOT make it pass by doctoring a test mock/stub (e.g. enhancing the shared `tests/__mocks__/nextcloud-vue.js` `NcListItem` stub to render a prop). The user wants **real functionality**, not mock workarounds.

**Why:** A mock-patched green test hides whether the product code actually works and couples the suite to stub internals.

**How to apply:** Fix the real component logic when there's a genuine bug. When a failure is only a test-harness artifact (e.g. `@nextcloud/vue` is globally mocked so a stubbed `NcListItem` never renders its `name` as text), assert the component's OWN responsibility instead — e.g. that CnTalkTab derives the title and binds it to `NcListItem`'s `name` (check the rendered `name` attribute / computed `roomTitle`), rather than asserting the stub's rendered text. Never weaken a mock to fake a pass. Related: [[fix-all-issues-encountered]].
