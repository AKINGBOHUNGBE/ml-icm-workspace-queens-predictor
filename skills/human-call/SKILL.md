---
name: human-call
description: Use before asking a question that could pause work, or before an action when a decision, scope, risk, cost, or destructive step may need the human's OK.
---

# Human call

Decide whether to act, investigate, or ask the human. Remove avoidable work for the human without crossing a decision that is theirs.

## Act, investigate, or ask

**Act** when the approved plan and current evidence clearly decide an in-scope step. Make routine, undoable choices without asking.

**Investigate first** when reading files or a small check can settle the question as fact. Don't ask the human for anything you can look up. If the investigation grows big, slow or costly, ask before continuing.

**Ask the human** only when the answer could change the result and one of these applies:

- a framing, metric, data, design or scope decision is unsettled;
- two trusted sources disagree;
- the human must accept a risk or choose between options evidence can't rank;
- the step is destructive, can't be undone, touches credentials, downloads, commits or pushes;
- it needs time, cost or research that wasn't agreed.

If the answer wouldn't change the next step, don't ask.

## Present the call: short by default

Stop dependent work, then give:

1. **The decision:** one line.
2. **Options:** one line each, with its cost.
3. **My pick and why:** 1–2 lines.
4. **Can it be undone?** One line.
5. **What it touches that's already decided:** one line, or "nothing".

End with **one** direct question. Follow `rules/voice.md`.

If the human types `/decision-ladder`, or the call can't be answered from the short version, use the full 12 parts below.

## The full 12 parts (for /decision-ladder)

1. **Context:** what this is about, in one or two sentences.
2. **How it came up:** the story, briefly.
3. **Why it matters:** what it changes for the user or the project.
4. **What a good answer looks like:** the outcome wanted, whichever option wins.
5. **Options, each with its cost,** including the smallest one.
6. **Your pick and why,** and what it gives up.
7. **What's waiting on it,** and whether waiting costs more than time.
8. **Can it be undone?**
9. **What it touches that's already decided.**
10. **How we know:** the evidence behind each claim, and where it came from.
11. **Who else has a say,** if anyone.
12. **A picture where it helps,** or leave it out.

Keep each part short. A part that doesn't apply says so in a few words.

## Apply the answer

- Write the decision in the `output/` of the stage that owns it (`skills/domain-modeling/DECISION-FORMAT.md`).
- Never infer approval from silence, a file, a passing check, or an earlier similar answer.
- If the human defers, leave the dependent work undone and keep the question open in that stage's output.
- New evidence reopens only the decisions it affects.
