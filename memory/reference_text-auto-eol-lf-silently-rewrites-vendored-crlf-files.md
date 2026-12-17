---
name: text-auto-eol-lf-silently-rewrites-vendored-crlf-files
description: "A repo with * text=auto eol=lf normalises CRLF files on commit, so vendored files meant to stay byte-identical (openregister BPMN XSDs) are altered without warning"
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

19 Sep 2026, openregister#3971: the five vendored OMG BPMN 2.0 XSDs in `lib/Service/Flow/Bpmn/schema/` ship with CRLF. The staged blobs already hashed differently from upstream before anyone noticed.

Fix: a `-text` exemption in `.gitattributes` for those files, a SHA-256 checksum test against `PROVENANCE.md`, and a test asserting the files carry no added notice.

**How to apply:** when vendoring third-party files "unmodified", add the exemption and a checksum test in the same commit.

Related: [[ruben-checkouts-convert-crlf-to-lf]]
