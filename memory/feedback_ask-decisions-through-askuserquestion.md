---
name: ask-decisions-through-askuserquestion
description: "Ruben wants decisions asked through AskUserQuestion, batched; since 2026-11-22 he delegates remaining product/spec decisions to me (decide, log, report), except reserved actions"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

When work reaches a decision that is Ruben's (scope, design choice, release, anything outward-facing or not mine to settle), ask it with the AskUserQuestion tool, batched, with a recommended option first. Do not end a reply with "Do you want me to...?" in prose.

**Why:** Ruben, 2026-10-02: "ask me als decisions trough ask user question", after I ended a report with the integriq DSO design decision as a prose question.

**How to apply:** collect the open decisions, ask them in one AskUserQuestion call (max 4), then act on the answers. Still batch them (CLAUDE.md: never one at a time mid-run). A routine choice with an obvious default is not a decision: pick it and say so.

Related: [[working-style]].

**Earlier wording from Ruben:** 2026-10-01 (a client planning round): "use the ask user function to ask me all the questions one by one". 2026-10-03 (portal-design, the mandate holder question): "ask me this through ask user question with explanations". So for a planning round, put each question as its own AskUserQuestion item, each with a short explanation of the options and their consequence, recommended option first.

**Exception, 3 Nov 2026 22:30:** Ruben went to bed: "make all future decisions yourself". For that night, decide with the recommended option and log it in R20/DECISIONS-FOR-RUBEN.md instead of asking. Scope: that night's run, not a standing change.

**5 Nov 2026, Ruben: "ask me all decisions through AskUserQuestion".** The night-of-3-Nov exception (decide yourself) is over; every product or board call goes to him as an AskUserQuestion, batched, recommended option first.

- Repeated 2026-11-10 ~09:10Z ("Always use ask user question feature to ask me desicions") after I listed four lane decisions as prose bullets with "holding them to batch". Holding is fine; listing them as prose is not: ask them in AskUserQuestion at once.

**Update 2026-11-22 (Ruben):** "I'm going to let you make all remaining decisions yourself." For the current programme (thematiq, launchpad, then dossiq and the rest), decide open product/spec questions yourself, recommended option first, log each decision with its reason in the ledger (`~/memcap-work/sig/STATE.md`) and the PR body, and report them afterwards. Still ask for things the standing rules reserve to him: pushes to fleet `main`, merges outside the standing permissions, anything outward-facing beyond the repos, and the never-do list.

- 27 Oct 2026 (screens run): "Keep adding all decisions to DECISIONS-FOR-RUBEN.md, but use ask user question feature right now to ask me any open questions. I also need a time indication for the remaining work." So calls I make myself are logged in `R20/DECISIONS-FOR-RUBEN.md` as overrulable, the open ones go to AskUserQuestion at once, and every status answer carries a time estimate (a step/time table, with what can slow it down).

**25 Nov 2026 13:45 CET (Ruben, replaces the 22 Nov delegation for the coordinator):** "Ask me all decisions through AskUserQuestion." The coordinator collects every open question from the state branch's COORDINATOR-QUEUE.md (lanes still skip the task and queue the question, never ask), batches them 4 per AskUserQuestion call with the lane's recommendation first, records the answers in FINISH-ORDER.md DECISIONS, and marks the queue handled. 17 decisions were asked this way in five calls on 25 Nov.

- Earliest instance, about 9 Sep 2026: "i'm going to bed now so lets stack all user questions until we are done so that i can answer them tomorrow morning through the ask user question feature." I kept `QUESTIONS-FOR-RUBEN.md`. Each question recorded the assumption taken so work could continue, and the few that mattered went at the top (34 were stacked by the end).

**2 Dec 2026 ~22:10 CET (Ruben, again):** "ask all questions and decisions through ask user question." I had left open items as text at the end of status messages ("still waiting on you: switch off these four routines"); he wants every open question and every decision in an AskUserQuestion call, never as a closing line of text. How to apply: before ending a turn, if anything needs Ruben (a decision, a manual action, a confirmation of a peer-relayed directive), put it in AskUserQuestion with the recommendation first; a status message carries no open asks.
