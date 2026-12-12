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

**PLUTO**:
New York City's public table of tax lots, with one row per lot: its address, ZIP, size, building and year built. We always mean version 24v2, released before the 2025 sales we predict.
_Avoid_: property database, lot file

**Breezy Point**:
The private co-op community in ZIP 11697. Its many separate homes sit on three giant tax lots, so **PLUTO** describes the community, not each home.
_Avoid_: the mega-lots, the co-op lots

**Typical**:
The median over one- to three-family homes in a ZIP, taken from **PLUTO**. It describes size or assessed value, never sale price.
_Avoid_: average, normal
