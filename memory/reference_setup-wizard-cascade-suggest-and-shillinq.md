---
name: setup-wizard-cascade-suggest-and-shillinq
description: CnSetupWizard abstract cascade/suggest choice features + double-Next fix + shillinq/pipelinq Phase-D adoption + seed-perf gotcha
metadata:
  node_type: memory
  type: reference
  originSessionId: a572df6f-ea14-43fa-be45-747ced3c16c9
  hub: hub_platform
  visibility: public
---

CnSetupWizard (ADR-042 first-time setup wizard) — Phase-D adoption + UX hardening, COMMITTED+PUSHED 2026-06-23.

**Double-Next fix (the key architectural change):** CnSetupWizard previously rendered its OWN per-step Back/Next buttons inside each step body AND CnWizardDialog renders its footer nav → two Next buttons. Fixed by removing all in-body nav and routing navigation through CnWizardDialog's footer via the `:validate` prop. `validateStep(stepId)` intercepts Next/Submit: persists choice/config-fields steps (POST /api/setup/config) before advancing, blocks advance past a required choice (no selection) or an un-run required run-action ("Please run this step before continuing."). run-action steps keep ONLY an in-body "Run" button (it's an action, not nav). Returning a string from validate surfaces it as CnWizardDialog's error banner + blocks.

**New abstract choice-step features (schema + CnSetupWizard):**
- `dependsOn` (parent configKey) + `optionsByParent` (map parentValue→options[]): a dependent choice is disabled until the parent is set and draws its options from the parent value. onChoice resets+clears children when parent changes.
- `suggestFrom` (parent configKey) + `suggestMap` (map parentValue→value): auto-suggest a default from an earlier choice, still user-overridable (tracked via `userTouched` per step; applied in onChoice's suggest loop + onStepChange entry).
- summary step: `summaryItems` computed lists every non-summary step with the selected value (choice label / config field values) + done marker (info always done; choice=hasChoice; run-action=isStepDone); renders optional body note.
All run-action/choice/summary steps now take a `body` note (empty run-action steps looked broken without it).

**v2 schema gaps fixed (canonical nextcloud-vue + hydra/scripts/schemas + vendored apps/tests/schemas — keep ALL in sync):** action.`route` (handler:'navigate' destination — runtime ALREADY read action.route via CnIndexPage/manifestActionDispatch; schema just lacked it); metric source kind `objectSum` + `field` (OR ad-hoc SUM aggregation); metric `cacheTtl` (hydra had these already; nc-vue had drifted behind). app validate-manifest.js scripts vendor the canonical v2 schema under tests/schemas (first SCHEMA_CANDIDATE) — pipelinq's was on the retired v1 schema, switched to v2.

**shillinq setup** = canonical block-on-required case: steps welcome / country (legal_country, required) / organisation type (legal_region, required, dependsOn=legal_country, optionsByParent nl=gemeente/provincie/waterschap/zzp/mkb, be=vzw/bv/eenmanszaak, de=gmbh/verein/einzelunternehmen) / RGS template (rgs_template, required, suggestFrom=legal_region → suggestMap gemeente|provincie|waterschap=bbv, zzp=zzp, mkb=mkb, etc.) / administration run-action (init-administration, required) / seed run-action (optional) / summary. SetupController.status() requiredDone = country+org+rgs+admin all set; seed rejected 422 until all set. New SettingsSection + AdminSettings(IDelegatedSettings) scaffold authorizes the actions. **pipelinq setup** = single required currency choice (EUR/USD/GBP/CHF); AdminSettings promoted ISettings→IDelegatedSettings; 'currency' added to SettingsService CONFIG_KEYS. setup block lives on the BASE manifest.json (manifest.d/* fragments only merge pages/menu per ADR-037).

**LIVE-VERIFIED on :8080** (shillinq, full flow): gating, single Next, country→org cascade (NL options appear), required-block on empty choice, RGS body + auto-suggest BBV from Gemeente, run-action bodies, required run-action blocks Next until Run, administration Run 200 ("Default administration created" — privileged server context, NO RBAC error), summary lists all steps + selected values (Nederland/Gemeente/BBV), Finish→shell (no reopen). useSetupStatus is cached per-appId so onSetupComplete→refresh() reactively flips phase setup→shell.

**GOTCHA — shillinq `seed` action is SLOW (>70s, request stays pending):** seedRgsTemplate(bbv) creates the full BBV chart of accounts via OR one object at a time. Not a wizard bug; flagged as a follow-up (batch/async + progress). The run-action MECHANISM is proven by the fast administration step. Object table oc_openregister_objects reads 0 (OR stores objects elsewhere) — don't use it to gauge seed progress.

**ENV/cache:** :8080 serves openregister/custom_apps/shillinq (postbuild syncs js/). shillinq-main.js is a FIXED-NAME chunk → browser caches hard; `?nocache=` query does NOT bust it. Real bust = CDP `Network.clearBrowserCache` + `setCacheDisabled` + about:blank bounce (via browser_run_code_unsafe). Users testing live must hard-refresh (Ctrl+Shift+R).

**Commits (all pushed):** nc-vue a8d0943f (feat/dashboard-embeddable — schema already landed via racing orchestration in HEAD; only CnSetupWizard.vue was mine), shillinq 42c8439a, pipelinq 130c95f6 (backend) + fcbf31da (manifest setup, surgically isolated from co-located dateChip dashboard WIP that is NOT mine — left uncommitted), procest 917ffeeb2, hydra 836d1bcc (all development). Racing orchestration auto-commits working-tree files on these repos — verify HEAD before assuming a file is uncommitted.
