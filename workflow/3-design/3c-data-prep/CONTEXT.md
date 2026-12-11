# 3c · Data prep

```yaml
stage: 3-design / 3c-data-prep
job: Decide how to prepare the data so it fits each chosen model.
reads:
  - workflow/2-understand-data/output/data-notes.md
  - workflow/3-design/3b-models/output/models.md
rules:
  - rules/ml-rules.md → 7 (real numbers), 13 (data before complexity)
writes:
  - output/data-prep.md
steps:
  - Encoding - for each category column, does each model need it encoded, and how?
  - Scaling and skew - only where a chosen model needs it.
  - Imbalance - check the real class share, then pick weights, undersampling, or nothing.
  - Outliers - separate errors from rare-but-real values; decide fix, drop or keep.
ask_you:
  - each of the four choices
done_when:
  - every choice names the model it's for, with a why (≤ 4 bullets)
  - the imbalance choice uses the real class share from stage 2
never:
  - create synthetic data (e.g. SMOTE) without the human's OK
  - one-hot encode a category with many values
next: 3d-features
```

## Why this substep exists
- Prep that doesn't fit the model either does nothing or quietly hurts it.

## More detail
- PHILOSOPHY.md → Step 11
