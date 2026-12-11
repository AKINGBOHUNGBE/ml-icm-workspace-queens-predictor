# 3a · Test plan

```yaml
stage: 3-design / 3a-test-plan
job: Decide how we split the data so the final score can be trusted, and what every model must beat.
reads:
  - workflow/1-frame/output/frame.md
  - workflow/2-understand-data/output/data-notes.md
rules:
  - rules/ml-rules.md → 8 (no random split if time matters), 9 (locked test set), 11 (benchmark first)
writes:
  - output/test-plan.md
steps:
  - Check whether the data has an order in time, or uses the past to predict the future.
  - Propose the locked test set and why it represents the real future.
  - Propose how to cross-validate on the rest, and whether to stratify.
  - Propose how we'll check the splits look alike (class share, histograms, PSI).
  - Propose a simple benchmark every model must beat.
ask_you:
  - the locked test set
  - the cross-validation method
  - the benchmark
done_when:
  - each choice has a why (≤ 4 bullets)
  - the locked test set is named and marked "untouched until stage 6"
never:
  - use a random split when the past predicts the future
next: 3b-models
```

## Why this substep exists
- The test set is our ruler. A bad ruler makes every score meaningless.

## More detail
- PHILOSOPHY.md → Steps 8–9
