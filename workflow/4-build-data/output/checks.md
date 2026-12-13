# Checks

Written by `pipeline/build.py` each time it runs. Don't edit by hand.

| Check | From | Expected | Got | Result |
|---|---|---|---|---|
| Eligible 2025 sales matched to PLUTO | Brief | 7,908 | 7,908 | ✅ |
| Labelled 2025 rows, with Breezy Point | Brief | 7,894 | 7,894 | ✅ |
| January–June rows, with Breezy Point | Brief | 3,750 | 3,750 | ✅ |
| January–June share of `1`s, with Breezy Point | Brief | 54.1% | 54.1% | ✅ |
| July–December rows, with Breezy Point | Brief | 4,144 | 4,144 | ✅ |
| July–December share of `1`s, with Breezy Point | Brief | 53.1% | 53.1% | ✅ |
| Breezy Point rows removed | Stage 2 | 51 | 51 | ✅ |
| Final January–June rows | Stage 2 | 3,723 | 3,723 | ✅ |
| Final January–June `1`s | Stage 2 | 2,014 | 2,014 | ✅ |
| Final July–December rows | Stage 2 | 4,120 | 4,120 | ✅ |
| Final July–December `1`s | Stage 2 | 2,187 | 2,187 | ✅ |
| Known label: ZIP 11370, 2025-06-05, $1,260,000 | Stage 2 | $996,944 from 76 sales, label 1 | $996,944 from 76 sales, label 1 | ✅ |
| Known features: 19-24 81 Street | Stage 3 | 0.63, 0.83, 0.89, A5, 80 years, 2 floors, 1,224 sq ft, attached | 0.63, 0.83, 0.89, A5, 80 years, 2 floors, 1,224 sq ft, attached | ✅ |
| No peeking: later sales change no feature | Spec | yes | yes | ✅ |
| `features.py` alone matches the table | Spec | yes | yes | ✅ |

**Why the final table has 51 fewer rows than the brief:** we leave out ZIP 11697 (Breezy Point) on purpose. Its sales sit on three giant co-op lots, so every home on a lot would get the same features. The reasons are in `workflow/2-understand-data/output/data-notes.md`.
