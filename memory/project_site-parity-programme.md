---
name: site-parity-programme
description: portaliq React portal (/portal) ported to the Vue site renderer (/site) and retired; thematiq (EXAMPLE) school themes; learniq parent portal on /site. Ledger and live scripts under ~/memcap-work/site-parity/.
metadata:
  node_type: memory
  type: project
  originSessionId: 55a83829-5d57-4ef5-a70c-b3bf17e916df
  modified: 2026-10-02T07:01:50.300Z
  hub: hub_programmes
  visibility: public
---

Ruben, 2026-10-01: "everything should be ported to vue /site, parity reached, /portal retired", plus four thematiq example themes named "(EXAMPLE) ..." (basisschool, voortgezet, college = mbo, opleider) and learniq example profiles provisioning a themed portal.

State 2026-10-02: DONE and live-verified on :8090 (lq-throwaway instance): slices a-g merged (portaliq #1019 #1023 #1025 #1028 #1029 #1026 #1030 #1032 #1065 #1072), thematiq#765, learniq #1581 #1583 #1608. /portal answers 302 to /site keeping query (fragment kept by the browser); /portal/api/*, manifest, sw.js, embed stay. Follow-ups also merged 2026-10-02: value labels (portaliq#1074, learniq#1610: Dutch statuses and enum options, live-verified), docs (hydra#731, dossiq#3236), Bijlage file field (learniq#1612) and single-option preselect (portaliq#1080), the last two NOT yet live-verified because another session had :8090's learniq on its own branch. Withdraw follow-up merged and live-verified 2026-10-02: dossiq#3247 #3251, portaliq#1099 #1108 #1112 #1114, openregister#4263 (calc refs as system + tenant guard), market-intelligence#201-#204, tilburg-woo-ui#461; row 2.47 = yes. Final round 03-04 Oct: portaliq#1118 #1144, dossiq#3253, openregister#4276 (folder creation = bookkeeping, no object save on read), tilburg-woo-ui#462; live: labels in portal locale, report-card subjects, SW v5 (token no longer cached) all verified. Lesson: a before/after control must run on the SAME code version. Left open: tilburg-woo-ui still mounts at /portal (redirects now); dossiq capabilities row 2.47 note comes from the corpus.

Final round 03-04 Oct (DONE): portaliq#1118 #1144, dossiq#3253, openregister#4276 (folder creation is bookkeeping, a file read never saves the object), tilburg-woo-ui#462. Live-verified: contributed labels follow the portal locale, report cards name each subject, service worker v5 (sign-in token no longer written to Cache Storage). Lesson: a before/after control must run on the SAME code version; I compared a pre-#1129 failure with a post-#1129 pass and called it a bug.

CLOSED 2026-10-04: portaliq#1153 (InstanceLoopback: self-calls reach this instance behind port mappings/proxies; admin setting 'Calls to this server', live-verified) was the last item. Clones deleted; ledger and live scripts remain under ~/memcap-work/site-parity/ (no clones left: re-clone to resume anything).

**Why:** Ruben saw learniq's parent portal render in the bare React portal instead of the NL Design (Tilburg Woo UI) look.

**How to apply:** resume from `~/memcap-work/site-parity/STATE.md` (log at the bottom) and `brief.md`/`slice-contract.md`. Live check scripts: `coord-live/live-check.mts` and `absence-form.mts` (Playwright from the learniq-site clone's node_modules; selectors are Dutch now). Merge gate lesson: [[classifier-blocks-unreviewed-admin-merge]].
