# 2 · Understand data

```yaml
stage: 2-understand-data
job: Find out what data we really have, what one row is, and how the label is made.
reads:
  - workflow/1-frame/output/frame.md
  - GLOSSARY.md
  - the data sources the human names
rules:
  - rules/ml-rules.md → 4 (one row first), 5 (request-time features), 6 (no leakage), 7 (real numbers)
writes:
  - output/data-notes.md       # sources, one row, label rule, counts, leaky columns
  - output/data-dictionary.md  # what each source column means
  - output/data/raw/           # raw files (git-ignored)
steps:
  - Record each source: where it comes from, its version, and whether we can reach it at request time.
  - Turn any PDF data dictionary into output/data-dictionary.md.
  - Propose what one row is and how repeats of the same thing are handled.
  - Write the label rule in plain words; count rows kept, dropped, and per class.
  - Confirm every planned column exists in the real files.
  - List columns that would leak the answer, with why.
ask_you:
  - what one row is, and how repeats are handled
  - the label rule
done_when:
  - counts are recorded from the real data (kept, dropped, per class)
  - every planned column is confirmed in the real files
  - leaky columns are named with why
  - new project words are in GLOSSARY.md
never:
  - download data without the human's OK
  - write a number that didn't come from running on the real data
next: 3-design
```

## Why this stage exists
- Stage 1 is what we wish for; this stage is what's actually in the data.
- Most "cheating" columns get caught here, before they reach a model.

## More detail
- PHILOSOPHY.md → Steps 4–7
