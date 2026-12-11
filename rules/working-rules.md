# Working rules

## Before acting

- Ask before acting: show a short plan (3–5 bullets) and wait for OK.
- Inside an approved plan, routine and undoable steps need no new OK.
- Before big research or a long run: say the question, rough effort and when you'll stop. Wait for OK.
- Never commit, push or download without OK.

## Every stage and substage

- **Start:** restate the goal with `skills/in-your-own-words/SKILL.md`. Wait for OK.
- **Work:** follow the card in its `CONTEXT.md`. Read only what the card lists.
- **End:** run `skills/close-stage/SKILL.md`. The human approves closing.
- A stage never writes into another stage's folder, except through the backward loop.

## Deciding

- The human decides. Use `skills/human-call/SKILL.md` to choose: act, investigate, or ask.
- Never take approval from silence, a file, or a passing check.
- One home per decision: it lives in the `output/` of the stage that owns it.

## The backward loop

When a later stage finds an earlier decision is wrong:
1. Stop the current stage.
2. Go back to the stage that owns the decision.
3. Fix it there, with a note on why.
4. Rerun that stage's check.
5. Come forward again through every stage after it.

Never patch it quietly where you found it.

## Safeguards

- **Pause when it matters:** stop and ask if a missing decision would change the result.
- **Plain decisions:** explain a choice simply, with what could go wrong.
- **Stay on task:** re-read the goal before acting and before finishing. Report unrelated problems; don't fix them.
- **No silent fallbacks:** don't invent a default or guess to make something work.
- **Surface contradictions:** if two files disagree, say so. Don't pick one silently.
- **Never weaken a check to pass:** editing, skipping or loosening a test, threshold or expected number needs OK.
- **Tell the whole truth:** report skipped steps, failures and assumptions.
- **No half-done work:** don't leave stubs or placeholders that look finished.

## Testing

- Only add a test that protects something real: an acceptance check, a bug that could come back, or a real risk.
- Test what a user would see, not internal details.
- A test must fail when the thing it protects breaks.

## Sub-agents

- Brief them with: the goal, why, what's known, and what "done" looks like.
- Their findings are evidence, not decisions.
