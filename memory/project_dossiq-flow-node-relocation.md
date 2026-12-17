---
name: dossiq-flow-node-relocation
description: "2026-09-28 programme moving dossiq's generic flow nodes to their owners (OR, filinq, decidiq); DONE, all five PRs merged; open follow-ups are webhooks and a live run"
metadata:
  node_type: memory
  type: project
  originSessionId: 8adde707-0bfe-442f-9042-1e5673678793
  modified: 2026-09-28T15:50:19.813Z
  hub: hub_programmes
  visibility: public
---

DONE 2026-09-28. dossiq's lib/Flow registered 18 nodes, most generic (Ruben's code review). Merged:
- dossiq#3172: scheduleReminder deleted (job class never existed); RetiredNodeMap + RewriteRetiredFlowNodes repair step.
- openregister#4120: send-email takes addresses, `externalRecipients: none|object|any`, emits FlowEmailSentEvent.
- filinq#1224: filinq.generate-document + DocumentGenerationRequestedEvent / DocumentGeneratedEvent (files land in acting user's Files DocuDesk/<ns>/<objectId>).
- decidiq#1425: decidiq.request-decision (config identical to dossiq's; sourceApp `decidiq-flow`).
- dossiq#3180: 11 nodes removed, map rows + translators, RetiredActionRunner for case-type-declared actions, listeners file mails/documents on the case, DecisionConcludedListener accepts decidiq-flow, Generate-document button via filinq event.

Kept in dossiq (Ruben): setStatus (resolves status by role/name per case type incl. inheritance), createSubCase, createTask, askPerson, ensureCommittee, besluitvormingPublish, resumeTerm.

- integriq#2246 + dossiq#3183 (lane F): SourceRequestedEvent find-or-creates a Source per base URL (slug url-<scheme>-<host>[-<port>], IRemoteHostValidator); `{{ @item }}` whole-item placeholder; dossiq webhook steps now map to openconnector.source-call. Declared transition webhooks with no acting user fail as unattributed.

**Open follow-ups:** no live flow run on an instance was done for any lane; hydra gates on dossiq#3180 not rerun after last fixes (53/101 inherited). Behaviour changes: mail only to addresses on the case; notifyRole drops schema role-to-group; decision tables copied at upgrade; case flow needs filinq.

**Why:** OR's FlowNodeRegistrationListener already shipped send-email/notification/user-task and says "human decisions are decidiq's"; dossiq's rationale cited a stale node list.
**How to apply:** lesson for lane briefs: TMPDIR must be OUTSIDE the git clone (MigrationVersionBumpCheckTest builds a non-repo dir under sys_get_temp_dir), and phpunit needs --no-coverage for a clean exit on this box. Related: [[shared-analyser-caches-lie-under-parallel-lanes]].

Ruben-facing follow-up from the same session: after all PRs merged, Ruben's editor still showed `apps-extra/procest` on a 14-Sep feature branch with a corrupt remote ref, so "done" read as false. See [[a-merge-on-github-does-not-reach-rubens-mounted-checkout]]. Also, `decidesk` (decidiq) checkout was on an unpushed branch with 52 local-only commits, so the instance lacked `decidiq.request-decision`; left untouched as possibly another session's work.
