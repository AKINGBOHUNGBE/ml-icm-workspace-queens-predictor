# Results

Written by `experiment/run.py`. Lower Brier is better. Spread is how much it varies across the four rounds.

| Run | Brier | Spread | Gain over benchmark | Rounds won vs benchmark | ROC AUC | Versions | What it showed |
|---|---|---|---|---|---|---|---|
| `0-home-type` | 0.2311 | 0.0037 | – | – | 0.634 | 1 | Home type alone beats always answering the overall share (0.2478), so it does carry some signal. This is the score to beat. |
| `1-logistic` | 0.1885 | 0.0018 | +0.0426 | 4 of 4 | 0.783 | 1 | Beats the rule in all four rounds, as predicted. Size and value compared with the ZIP add a lot beyond home type. |
| `2-catboost` | 0.1839 | 0.0053 | +0.0471 | 4 of 4 | 0.790 | 1 | Beats logistic regression in all four rounds, as predicted, but by 0.0046 on average. That's just under our 0.005 bar, so it doesn't replace the simpler model yet. |
| `3-catboost-no-zip` | 0.1848 | 0.0039 | +0.0462 | 4 of 4 | 0.790 | 1 | Almost no difference, as predicted: 0.0009 worse without ZIP, and ZIP helped in only two of four rounds. Dividing by the ZIP's typical home already covers most of it, so we drop ZIP. |
| `4a-logistic-fewer` | 0.1896 | 0.0013 | +0.0414 | 4 of 4 | 0.780 | 4 | Fewer features scored slightly worse, not better. But keeping 4 (overlap limit 0.9) costs only 0.0018 against all 9, well under our 0.005 bar. Forcing out building size or assessed value (limit 0.7) costs 0.0060, so that pair isn't redundant. |
| `4b-catboost-fewer` | 0.1864 | 0.0038 | +0.0447 | 4 of 4 | 0.786 | 4 | Fewer features scored slightly worse, not better. Keeping 7 (overlap limit 0.9) costs 0.0015 against all 9, under our bar. Keeping 4 costs 0.0051 and loses all four rounds, so that's too few for CatBoost. |
| `5a-logistic-tuned` | 0.1903 | 0.0015 | +0.0408 | 4 of 4 | 0.778 | 20 | Tuning changed almost nothing (0.1903 to 0.1903). With 4 features, the standard settings were already about as good as it gets. |
| `5b-catboost-tuned` | 0.1836 | 0.0037 | +0.0475 | 4 of 4 | 0.791 | 50 | Tuning improved CatBoost by 0.0028 (0.1864 to 0.1836). It beats tuned logistic regression (4 features) by 0.0067 and wins all four rounds, as predicted, so it clears our 0.005 bar. Against logistic regression with all 9 features (run 1) the gap is 0.0049, just under it. |
