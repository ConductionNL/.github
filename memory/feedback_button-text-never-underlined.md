---
name: button-text-never-underlined
description: "Ruben (23 Oct) — text in buttons is never underlined and a link styled as a button never takes the link colour; thematiq's anchor rules (`a {text-decoration !important}`, `a:not(#header a){color:…link}`) cause it on <a> buttons"
metadata:
  node_type: memory
  type: feedback
  hub: hub_ui-layer-traps
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-23T07:42:55.369Z
  visibility: public
---

23 Oct, dossiq dashboard: "Open deze zaken" / "Naar het werkbord" (outlined) and "Zaak openen" (primary) rendered as `<a>` showed underlined link-blue/white text, while the real `<button>` "Termijn opschorten" was fine. Ruben: "text/links in buttons should never be underlined".

**Why:** thematiq (nldesign) styles every anchor with `!important` underline and link colour; anchor-buttons (NcButton with href/to, router-link buttons, NcActionLink) inherit it. Same root cause as the blue "Geavanceerd" (#1385) and the blue Acties-menu links (#1389).

**How to apply:** fix it once, generically, in thematiq: anchors that are buttons keep their variant's text colour and `text-decoration: none` in every state. When a board shows a blue/underlined control, first check whether it is an `<a>` hit by these rules before touching the app. Related: [[the-drawn-boards-are-the-ui-canon]].
