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
  - output/frame.md
steps:
  - Question the human about the user and their decision (/grill-with-docs).
  - Propose the easiest task that still helps the user.
  - Propose one main metric, plus a few supporting ones.
  - Say whether the user needs a class, a probability, or both.
  - Write one example request and the answer we'd give back.
ask_you:
  - who the user is and what they decide
  - the task type
  - the main metric
done_when:
  - user, decision, task and main metric each have a why (≤ 4 bullets)
  - the example request and answer are agreed
  - new project words are in GLOSSARY.md
never:
  - pick the main metric without the human
  - use accuracy as the main metric
next: 2-understand-data
```

## Why this stage exists
- A model is only useful if it helps someone make a decision.
- Choosing the metric first stops us moving the goalposts later.

## More detail
- PHILOSOPHY.md → Steps 1–3
