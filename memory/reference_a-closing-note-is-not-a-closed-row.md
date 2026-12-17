---
name: a-closing-note-is-not-a-closed-row
description: Closing commits wrote prose into each parity row's note and never updated dq or built.state, so 32 built capabilities still read as gaps on a public page
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

Measured 2026-09-22 on the dossiq parity ledger (`procest/_ledger/parity-ledger.html`,
market-intelligence, branch `development`) and on the page it feeds,
dossiq `src/data/capabilityComparison.json`.

Sixteen buildable rows were genuinely built and merged over 2026-09-19/20. Each
closing commit appended `CLOSED <date> by dossiq#NNNN (<sha>): <prose>` to the
row's `dqnote`. **Not one of them touched the machine-readable fields.** So on
`development`, after all the work was done:

- 16 rows closed by a merged PR still rated `dq: "no"` or `"partial"`
- 4 of those (4.20, 11.2, 11.13, 11.26) still said `built: {"state": "none"}`
  while naming a merge sha in their own note
- 16 further rows the gap scan verdicted `have` were never re-rated either
- 3 rows (7.7, 11.22, 13.11) had the ledger at `yes` and the page at `partial`,
  so the two records disagreed in BOTH directions and neither was current

The page's own `reratedOn` read `2026-09-14`, before the 09-19 scan and the
entire 09-20 build wave. Net effect: roughly thirty capabilities we have were
publicly advertised as missing or partial, on a competitor comparison.

🔑 **The prose and the fields are two records, and only the fields are counted.**
Anything that renders, sorts, filters or sweeps reads `dq` and `built.state`. A
human-readable note saying CLOSED closes nothing. When a row has both a prose
field and a status field, a closing commit must write BOTH, and the review that
accepts it must diff the status field, not read the note.

The tell was a commit message that contradicted the data: `076bc2d` is titled
"Close the last two parity rows: 11.2 and 11.13" and its diff changes only
`dqnote`. `git show <sha> --stat` plus a parse of the blob before and after
settles it in one step; the commit title is not evidence.

**Do not fix this by sweeping every closed row to `yes`.** Row 4.20 is "Archive
export of closed cases (XML, SIP, TMLO/MDTO)" and what shipped was an export
dossier header action. That closes the build row and does not deliver TMLO/MDTO
SIP export. A mechanical flip would replace under-claiming with over-claiming,
which is the worse error on a comparison page. Rate against the full capability
sentence, and confirm the code is REACHABLE rather than merely present.

Related: [[the-instrument-answers-about-something-adjacent]] (the record answers
about the prose, not the status), [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]]
(prose that stops anyone checking), [[a-debt-ratchet-must-fail-when-the-number-goes-down]].
