# Winner

- **Decision:** CatBoost, tuned, with 7 features. Run `5b-catboost-tuned`, chosen by the human on 2026-12-13.
- **Score:** Brier 0.1836 on average over the four practice rounds. The benchmark scored 0.2311.
- **Options considered:**
  - Logistic regression, tuned, 4 features: 0.1903. Simplest to explain, but 0.0067 behind.
  - Logistic regression, 9 features: 0.1885. Closest rival, 0.0049 behind.
- **Why:**
  - It beat both versions of logistic regression in all four rounds.
  - It passed the rule set before any scores were seen: at least 0.005 better than the other tuned model, and at least 3 of 4 rounds.
  - Its extra features cost little at request time. They come from the same PLUTO record, except the ZIP median price, which we return anyway.
- **How close it was:** the gap to the 9-feature logistic regression is just under 0.005, and 0.005 is our own judgement.
- **Likely a bit flattering:** the settings were picked on the same four rounds that gave this score. The locked test will show the honest one.
- **Revisit if:** the seller needs one simple weight per feature more than a small gain in accuracy.
