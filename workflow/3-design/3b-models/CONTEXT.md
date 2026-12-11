# 3b · Models

```yaml
stage: 3-design / 3b-models
job: Choose at least two models to compare, and say why they fit this task and this much data.
reads:
  - workflow/1-frame/output/frame.md
  - workflow/2-understand-data/output/data-notes.md
  - workflow/3-design/3a-test-plan/output/test-plan.md
rules:
  - rules/ml-rules.md → 11 (benchmark first), 13 (data before complexity)
writes:
  - output/models.md
steps:
  - List which model types the task and the data size rule out.
  - Propose 2–3 models, from simple and explainable to more complex.
  - For each - what it assumes, and what prep it needs (encoding, scaling).
  - Say what the benchmark from 3a tells us that the models can't.
ask_you:
  - which models to compare
done_when:
  - at least two models plus the benchmark, each with a why (≤ 4 bullets)
  - each model's prep needs are listed for 3c
never:
  - choose a model the data size can't support without a stated reason
  - ensemble models that are already ensembles
next: 3c-data-prep
```

## Why this substep exists
- The task and data size narrow the choice before taste does.
- Prep and features (3c, 3d) must fit these models, so models come first.

## More detail
- PHILOSOPHY.md → Steps 9–10
