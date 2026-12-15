# 4 · Build data

```yaml
stage: 4-build-data
job: Turn raw data into a clean, labelled table with one command, using one shared feature module.
reads:
  - workflow/2-understand-data/output/data-notes.md
  - workflow/2-understand-data/output/data-dictionary.md
  - workflow/3-design/3c-data-prep/output/data-prep.md
  - workflow/3-design/3d-features/output/features.md
rules:
  - rules/ml-rules.md → 5, 6 (no leakage), 7 (real numbers), 14 (one feature module)
  - rules/working-rules.md → Testing
writes:
  - output/spec.md       # intent, scope, exclusions, acceptance checks
  - output/pipeline/     # the code, including the feature module
  - output/data/         # the clean labelled table
  - output/checks.md     # counts vs stage 2 and any reference numbers
steps:
  - Write spec.md and wait for the human's OK.
  - Build the whole path from raw files to labelled table, crude first.
  - Put feature code in one module - raw inputs for one case in, its features out.
  - Make one command rebuild the table from the raw files.
  - Compare counts with stage 2 and any reference numbers; explain every difference.
ask_you:
  - the spec
  - any count that doesn't match
done_when:
  - one command rebuilds the table from the raw files
  - counts match, or each difference is explained in checks.md
  - the feature module imports and runs on its own
never:
  - change an expected number to make a check pass
  - write feature code anywhere but the one module
next: 5-experiment
```

## Lesson from Stage 7

- **Check every record against data rules here, not only at serving.** Stage 4 only filtered what was in scope. Stage 7 added rules such as "year built from 1600 to 2025".
- If serving rejects a record that training used, the two build different features, and predictions change without any error.
- It happened: a "from 1800" rule rejected a home built in 1729. That changed ZIP 11370's typical lot size, and the example prediction moved from 0.1603 to 0.1611. The parity check caught it.
- **Better design:** one shared set of rules, used by training and serving. Here, a Stage 7 test proves the rules remove nothing training used.

## Why this stage exists
- Garbage in, garbage out: prove the data is right before any model sees it.
- The feature module is the one recipe that training and serving will share.

## More detail
- PHILOSOPHY.md → Steps 5–7, 17
