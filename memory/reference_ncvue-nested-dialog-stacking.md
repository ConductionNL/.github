---
name: ncvue-nested-dialog-stacking
description: "A dialog opened from a dialog painted UNDER its parent. Giving both masks the SAME z-index is not a fix — equal z-index falls back to DOM order, and NcDialog teleports to <body>, so order is a mount race. Fixed ncvue#193 → beta.200."
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_ui-layer-traps
  visibility: public
---

**Symptom (twice — 2026-07-12):** in OpenBuild's **Manage data** dialog, clicking **Add schema** opened the schema editor *underneath* the dialog that launched it.

**Why the first fix didn't hold.** It raised every NcDialog mask to one shared layer:
```css
.modal-mask.dialog__modal { z-index: 10005 !important; }
```
**Equal z-index does not establish an order.** Painting then falls back to **DOM order** — and `NcDialog` teleports its `.modal-mask` to `<body>`, so which mask is inserted first is a **mount-timing race**. Measured live with both open:

| dialog | DOM index | z-index |
|---|---|---|
| New schema (child) | **641** | 10005 |
| Manage data (parent) | **1143** | 10005 |

→ the parent painted over its own child. A different run produced the opposite order and looked fine. It was a **coin flip, not a fix** — which is exactly why the bug "kept coming back".

**The fix (ncvue#193 → beta.200, openbuild#158).** Give the nested dialog a strictly HIGHER layer so stacking no longer depends on insertion order:
```css
.modal-mask.dialog__modal   { z-index: 10005 !important; }
.modal-mask.cn-dialog--nested { z-index: 10010 !important; }
```
**Any dialog opened from inside another dialog must carry `class="cn-dialog--nested"`.** A plain `class` on the component reaches the mask via Vue 2 root-class fallthrough, even through two component layers (`CnSchemaFormDialog` → `CnTabbedFormDialog` → `NcDialog`) — precedent: `CnSupportDialog` puts `class="cn-support-dialog"` on its NcDialog and it lands on `.modal-mask`.

## The testing lesson (the important part)

The obvious test — "open it and check the nested dialog is on top" — **would have passed on a lucky DOM order and guarded nothing.** That is how the original bug survived a "fix".

Assert the **order-independent invariant** instead: `nested z-index > parent z-index`. And find the dialogs by their **visible name**, never by the class the fix adds — a test that selects `.cn-dialog--nested` only asserts that its own fix is still present. Against the old rule the correct test reports `Expected: > 10005, Received: 10005`.

Guard: `e2e/nested-dialog-stacking.e2e.js`. Live-verified under the **adversarial** order too (parent forcibly `appendChild`-ed after its child → still on top).

⚠️ A third stray `.modal-mask.dialog__modal` was seen in the wild — `cn-support-dialog` — sitting at 10005 on top of both. If clicks in a dialog mysteriously do nothing, enumerate `document.querySelectorAll('.modal-mask')` before assuming a z-index bug.

See [[verify-executing-code-not-the-deployed-bundle]], [[ncvue-fix-needs-every-consumer-rebuilt]].
