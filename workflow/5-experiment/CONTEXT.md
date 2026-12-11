# 5 · Experiment

```yaml
stage: 5-experiment
job: Find the best model and settings with small, repeatable experiments against the benchmark.
reads:
  - workflow/3-design/ (every substep's output/)
  - workflow/4-build-data/output/data/
  - workflow/4-build-data/output/pipeline/
rules:
  - rules/ml-rules.md → 2 (fixed metric), 9 (locked test set), 10, 11, 12 (one change per run), 13
writes:
  - output/spec.md                       # intent, scope, exclusions, acceptance checks
  - output/runs/<run-name>/config.yaml   # settings + expected result
  - output/runs/<run-name>/results/      # metrics, importance, explanations
  - output/results.md                    # one row per run
steps:
  - Write spec.md and wait for the human's OK.
  - Run the benchmark first.
  - For each run - write the expected result in config.yaml, change one thing, run it.
  - Save metrics, feature importance and explanations in the run's results/.
  - Add a row to results.md - run, main metric (mean and spread across folds), what it showed.
  - Propose the winner, with the evidence.
ask_you:
  - the spec
  - which comparisons to run
  - the winner
done_when:
  - the benchmark and every run rerun from their config.yaml
  - results.md compares every run to the benchmark
  - the human has chosen the winner
never:
  - use the locked test set
  - change the main metric
  - change two things in one run
next: 6-final-test
```

## Why this stage exists
- A good model comes from many small experiments, not one lucky run.
- Changing one thing at a time is the only way to know what helped.

## More detail
- PHILOSOPHY.md → Steps 9, 13–14
