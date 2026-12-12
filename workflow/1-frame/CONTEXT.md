# 1 · Frame

```yaml
stage: 1-frame
job: Decide who the model is for, what it helps them decide, and how we judge it.
reads:
  - GLOSSARY.md
  - the problem description the human gives
rules:
  - rules/ml-rules.md → 1 (user first), 2 (one main metric), 3 (probabilities)
writes:
  - output/frame.md   # includes one example input and one example output
steps:
  - Question the human about the user and their decision (/grill-with-docs).
  - Propose the easiest task that still helps the user.
  - Propose one main metric, plus a few supporting ones.
  - Say whether the user needs a class, a probability, or both.
  - Write one example input (request) and one example output (response), both as JSON.
ask_you:
  - who the user is and what they decide
  - the task type
  - the main metric
  - the example input and output
done_when:
  - user, decision, task and main metric each have a why (≤ 4 bullets)
  - the example input uses real values, the example output shows every field returned, and the human agreed both
  - new project words are in GLOSSARY.md
never:
  - pick the main metric without the human
  - use accuracy as the main metric
next: 2-understand-data
```

## Why this stage exists
- A model is only useful if it helps someone make a decision.
- Choosing the metric first stops us moving the goalposts later.

## Example input and output
- **Input:** only what the user would know and type in. Use real values from the data source, not placeholders.
- **Output:** every field we send back, with one line on what each means.
- Label made-up output numbers as made up. There is no model yet.
- On paper only. Build nothing here.

## More detail
- PHILOSOPHY.md → Steps 1–3
