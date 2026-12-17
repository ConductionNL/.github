---
name: a-second-lane-on-the-same-repo-must-read-the-first-lanes-state-before-building
description: "openregister lane B rebuilt four fixes lane A had already pushed, because its brief pointed at one draft file and not at lane A's STATE.md; also the mid-outage rule for the auto-mode classifier"
metadata:
  type: reference
  node_type: memory
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-28T18:38:02.406Z
  hub: ops-incidents
  visibility: public
---

28 Sep 2026, fix wave 2. When Ruben asked for more agents I split openregister's five unstarted issues off to a lane B in a fresh clone. Lane A had, minutes earlier, pushed a red-test-first branch for all five and written that in line 1 of its STATE.md. My brief for lane B named one draft test file in lane A's directory and said nothing about lane A's STATE.md. Lane B rebuilt #4105, #4106, #4102 and #4100 from scratch before it found the note; it then used lane A's branches for two and kept its own for three (one of which was better). About two hours of Opus time went to duplicated work.

**Why:** a coordinator's brief is the only thing a fresh lane reads. "Never touch that directory" plus one file path reads as "the rest of that directory is not for you". A lane already on the repo will have pushed things the coordinator's summary does not list yet.

**How to apply:** when a second lane joins a repo, the brief must say "read `<sibling>/STATE.md` first and use every pushed branch it lists before building anything", and the sibling must be told to push and record before the split. Better: send the scope change to lane A and wait for its acknowledgement with the branch list, then brief lane B with that list.

**Also from the day, the auto-mode classifier:** when every Bash/Write call answers "classifier gave no verdict", it is a server-side outage lasting minutes, not a denial. Lanes hit it too and hand back mid-task with their state unwritten. Rule: retry once, do not launch new lanes while it is down, and when it clears write the state file from the hand-back text before relaunching anything. Related: [[an-agent-handed-an-empty-value-invents-one]], [[a-lane-notification-saying-no-live-children-does-not-mean-its-helpers-are-dead]].
