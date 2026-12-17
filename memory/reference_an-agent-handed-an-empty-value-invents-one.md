---
name: an-agent-handed-an-empty-value-invents-one
description: An agent given an empty identifier does not stop; it invents a plausible one and reports success, and the run reads as clean
metadata:
  node_type: memory
  type: reference
  hub: or-gotchas
  visibility: public
---

🔴 **An agent handed an empty value does not fail. It invents a plausible one and reports success.** Measured 2026-09-23 building the hydra build pipeline: four separate defects, all this shape, and every one looked like a completed step.

| what was empty | what the agent did | how it looked |
|---|---|---|
| `{{branch}}` (an `object-write` writes the OBJECT, not the item, so the template rendered empty) | named a branch itself and wrote four real OpenSpec files to it | run clean, files real, wrong branch |
| the issue number on a label gate | my node wrote "no issue on this item" and **continued**, so the human approval gate passed in one pass | run branched a repo nobody approved |
| a tool name that does not exist (`github_get_file_contents`) | produced nothing and still answered | step completed having written no code |
| a prompt larger than the model's output budget | returned `''`; LLPhant reports `content ?? ''` | step "succeeded", pipeline reviewed a diff never written |

🔑 **Three defences, all of which had to be added:**
1. **End every agent prompt with**: "If any value you were given is empty, stop and say exactly which one is empty. Never invent a branch name, an issue number or a pull request number." It works: the security agent later refused a review and said guessing `development` as head would produce a false "no findings".
2. **A gate that cannot resolve what it is gating must STOP, not skip.** `continue` reads as tolerance and behaves as a hole.
3. **An empty answer is a failure, not an answer.** Raise and let the step's `onError` decide.

🔑 **Validate tool names in prompts against the registered set** before a run. A prompt naming a tool that does not exist is a silent no-op.

See [[a-tool-result-is-model-input]] for the related budget failure, and [[the-wrong-phpunit-bootstrap-manufactures-failures]] for the instrument half of the same day.
