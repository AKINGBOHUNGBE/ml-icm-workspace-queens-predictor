---
name: handoff
description: "Leave a short pointer note so a fresh session can pick up the work: where we are, how we got here, where we're going. Use for /handoff."
argument-hint: "What will the next session be used for?"
disable-model-invocation: true
---

Hand the work to a fresh session with a short **pointer note**: it says where to look, not what is there. Why: a summary goes stale, and the next agent believes it.

1. **File each fact in its home first.** A decision goes in its stage's `output/` ([DECISION-FORMAT](../domain-modeling/DECISION-FORMAT.md)). A new project word goes in `GLOSSARY.md`. An open question goes in its stage's `output/`.
2. **Check each pointer** against the files before writing it. Don't write from memory.
3. **Write pointers only**, in this shape:

   ```text
   Where we are:    stage 3b-models, choosing between two models
   How we got here: workflow/3-design/3a-test-plan/output/test-plan.md
   Next:            finish 3b, then close-stage
   Open for human:  workflow/3-design/3b-models/output/models.md → "Open questions"
   Human's words:   "Keep it to two models for now" (2026-12-11)
   Went wrong:      ran a long job without asking first → rules/working-rules.md "Before acting"
   Before relying:  check each pointer against the files
   ```

   - **Human's words:** quote only words the next step depends on that live only in this chat. One sentence each, with the date.
   - **Went wrong:** each miss the next session could repeat, in one line, with where its fix lives. Leave the line out if nothing went wrong.
   - Always keep the last line.

4. **Save it** as `HANDOFF.md` at the repo root. It's git-ignored. Give the human its path.

If the human passed arguments, they say what the next session is for: point "Next" there.

Leave out keys, passwords and personal details.

## Picking up a handoff

Read `HANDOFF.md`, check each pointer against the files, then restate the goal with `skills/in-your-own-words/SKILL.md` and **verify what you've learned with the human before continuing**.
