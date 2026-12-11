# 3e · Tune and explain

```yaml
stage: 3-design / 3e-tune-explain
job: Decide how we'll tune the models, explain their predictions, and spot drift later.
reads:
  - workflow/1-frame/output/frame.md
  - workflow/3-design/3a-test-plan/output/test-plan.md
  - workflow/3-design/3b-models/output/models.md
rules:
  - rules/ml-rules.md → 9 (locked test set), 10 (tune on development data only)
writes:
  - output/tune-explain.md
steps:
  - Choose a tuning method (grid, random, Bayesian) that fits the models and the laptop.
  - Choose how to explain predictions to the user (SHAP, gain, permutation, coefficients).
  - Plan drift checks for serving (PSI on key features, share of each predicted class).
ask_you:
  - the tuning method
  - the explanation method
done_when:
  - each choice has a why (≤ 4 bullets)
  - the drift plan names which features and which numbers to watch
never:
  - plan any tuning that touches the locked test set
next: 3-design consistency check (see ../CONTEXT.md)
```

## Why this substep exists
- If people can't understand a model, they won't trust it.
- Data changes over time; planning the drift check now means serving can include it.

## More detail
- PHILOSOPHY.md → Steps 14, 16, 20
