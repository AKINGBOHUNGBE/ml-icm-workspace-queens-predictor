# Glossary

Words whose meaning we agreed for **this** project. Nothing else.

- General ML terms (EDA, PSI, stratify…) don't go here.
- Source data columns go in `workflow/2-understand-data/output/data-dictionary.md`.
- Format: `skills/domain-modeling/GLOSSARY-FORMAT.md`.
- Filled by `/grill-with-docs` and `close-stage`.

## Language

**Eligible sale**:
A sale of a one- to three-family home (building class category `01`–`03`) at $10,000 or more, on a lot matched to PLUTO with a valid ZIP.
_Avoid_: valid sale, real sale

**Comparison window**:
The 12 months before a sale date, ending the day before it. The sale itself is never inside its own window.
_Avoid_: lookback, history period

**Above median**:
A price strictly higher than the median of the **eligible sales** in the same PLUTO ZIP during the **comparison window**. A price equal to the median is not above it.
_Avoid_: expensive, high-priced
