# 6 · Final test

```yaml
stage: 6-final-test
job: Train the winner on all development data, score the locked test set once, explain it, and package it.
reads:
  - workflow/5-experiment/output/results.md
  - workflow/5-experiment/output/runs/<winner>/config.yaml
  - workflow/3-design/3a-test-plan/output/test-plan.md
  - workflow/3-design/3e-tune-explain/output/tune-explain.md
  - workflow/4-build-data/output/pipeline/
rules:
  - rules/ml-rules.md → 9 (score once), 14 (one feature module)
writes:
  - output/final-test.md   # score, gap vs experiments, split checks, what drives predictions
  - output/package/        # model file, model-info.yaml, copy of feature module, example.json
steps:
  - Train the winner on all development data.
  - Score the locked test set once. Record it even if it's worse.
  - Explain the gap between the experiment score and the final score.
  - Compare the splits (class share, PSI on key features).
  - Explain what drives the predictions, and whether that makes sense.
  - Build package/ and check a fresh script reproduces example.json.
ask_you:
  - confirm the winner before the one-time score
  - what the gap means
done_when:
  - one final score is reported, with the gap explained
  - package/ loads in a fresh script and reproduces example.json
never:
  - score the locked test set more than once
  - retrain after seeing the score; use the backward loop instead
next: 7-serve
```

## Why this stage exists
- The locked test set is a sealed exam you sit once. Its own stage makes that a wall, not a promise.
- The package is everything serving needs, in one place.

## More detail
- PHILOSOPHY.md → Steps 15–17
