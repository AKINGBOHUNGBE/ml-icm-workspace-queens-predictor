# 3 · Design

```yaml
stage: 3-design
job: Make every modelling choice, with options and a why, before writing any code.
reads:
  - workflow/1-frame/output/frame.md
  - workflow/2-understand-data/output/data-notes.md
rules:
  - rules/ml-rules.md → all
writes:
  - each substep's output/
  - output/design-check.md   # the final consistency check
steps:
  - Work the substeps in order - 3a, 3b, 3c, 3d, 3e.
  - Close each substep (close-stage) and get the human's OK before the next.
  - If a later substep changes an earlier choice, go back, fix it there, and note why.
  - Write the consistency check - do test plan, prep, features and metric fit the chosen models?
ask_you:
  - each substep's choices
  - sign-off on the consistency check
done_when:
  - all five substeps have output/CLOSED.md
  - design-check.md finds every choice consistent, or lists what was fixed
  - every feature can be built from only what a request gives
never:
  - write model or pipeline code
  - skip a substep
next: 4-build-data
```

## Substeps

| Substep | Decides |
|---|---|
| `3a-test-plan` | Locked test set, cross-validation, benchmark |
| `3b-models` | Which models, and why |
| `3c-data-prep` | Encoding, scaling, imbalance, outliers |
| `3d-features` | Which features, how they're built and selected |
| `3e-tune-explain` | Tuning method, explaining predictions, drift checks |

## Why this stage exists
- Deciding is the real work. Building is cheap.
- The choices depend on each other, so they live in one stage but are made one substep at a time.

## More detail
- PHILOSOPHY.md → Steps 8–14, 16, 20
