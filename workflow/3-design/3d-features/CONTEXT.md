# 3d · Features

```yaml
stage: 3-design / 3d-features
job: Choose the features, how each is built from a request, and how we'll narrow them down.
reads:
  - workflow/2-understand-data/output/data-notes.md
  - workflow/2-understand-data/output/data-dictionary.md
  - workflow/3-design/3b-models/output/models.md
rules:
  - rules/ml-rules.md → 5 (request-time features), 6 (no leakage)
writes:
  - output/features.md   # table - feature, source, how built from a request, why
steps:
  - List candidate features, including ones built from raw columns (ages, ratios, averages).
  - For each - its source, and how to build it from only what a request gives. Drop any that fail.
  - Plan selection - most predictive first, then remove overlapping features.
  - Mark the number of features and the overlap threshold as experiment settings.
  - Decide whether compressing features (PCA) would help or hide meaning.
ask_you:
  - the feature list
  - the selection method
done_when:
  - every feature has a source and a "built from a request" line
  - the leaky columns from stage 2 are listed as excluded
  - selection thresholds are marked as experiment settings
never:
  - keep a feature that can't be built at request time
next: 3e-tune-explain
```

## Why this substep exists
- A feature that exists in training but not at request time makes the model useless.

## More detail
- PHILOSOPHY.md → Steps 5, 12
