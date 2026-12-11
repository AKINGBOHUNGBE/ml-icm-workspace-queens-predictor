---
name: close-stage
description: Close the current stage or substage. Check its done_when list against evidence, update GLOSSARY.md, and ask the human to approve. Use at the end of every stage and substage, or when the human types /close-stage.
---

# Close stage

Check that a stage is really finished, keep the docs current, and get the human's OK. Change no decisions or code while closing.

## Steps

1. **Find the stage:** the `CONTEXT.md` you're working in.
2. **Check `done_when`:** for each item, mark ✅ or ❌ with its evidence (a file and section, or a command and its output). No evidence → ❌.
3. **Check `writes`:** every listed file exists and has real content, not a placeholder.
4. **Check `never`:** say whether any line was broken. If one was, report it.
5. **Update `GLOSSARY.md`:** add project words that came up and were agreed (format: `skills/domain-modeling/GLOSSARY-FORMAT.md`). Never add general ML terms.
6. **Check agreement:** do this stage's outputs contradict an earlier stage? If yes, report it. It may need the backward loop (`rules/working-rules.md`).

## Report

Follow `rules/voice.md`. Keep it short:

```text
Stage:     3a-test-plan
Done:      ✅ 3 of 3   (or ❌ list what's missing)
Glossary:  added "comparison window"
Problems:  none   (or one line each)
Next:      3b-models
Close it?
```

## On the human's OK

Write `output/CLOSED.md` with the date and the human's words. Nothing else.

If the human says no, keep the stage open and fix what they named.
