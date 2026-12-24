---
name: reach-a-peer-session-through-a-notes-file-when-its-name-changes
description: "A peer Claude session (the build-all coverage coordinator) got a new name after each reboot, so release news and hand-offs were written to a file it reads, ~/memcap-work/build-all/coverage/NOTES-FROM-SCREENS.md, instead of sent by name."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

31 Oct to 1 Nov 2026: the coverage coordinator showed up as apps-extra-c0, then apps-extra-64, then another name after each reboot. Guessing names risked messages to the wrong session.
The screens coordinator wrote each npm version, merged PRs, and bugs found in the peer's apps (portaliq build, klacht phases, decidiq raw group ids) into ~/memcap-work/build-all/coverage/NOTES-FROM-SCREENS.md, which the peer's lanes read.
**How to apply:** for a long-running peer session, agree a notes file once and write durable hand-offs there; use SendMessage only for live coordination when ListAgents shows the peer unambiguously.

Related: [[hub_agent-orchestration]]
