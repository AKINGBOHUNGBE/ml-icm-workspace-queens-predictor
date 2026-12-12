# Models

### Models to compare

- **Decision:** logistic regression and CatBoost. Both must beat the home-type rule (`workflow/3-design/3a-test-plan/output/test-plan.md`).
- **Options considered:**
  - Random forest: easier to explain and harder to overfit, but ZIP and building class usually need converting to numbers, and averaging its trees can make it less sure than it should be.
  - XGBoost: works much like CatBoost, but usually needs more prep for categories.
  - Deep learning: 3,723 development rows is too few to justify it.
  - Price regression: the answer we return is a probability, not a price.
- **Why:**
  - One simple and one stronger model shows whether the extra complexity earns its place.
  - If CatBoost barely wins, the simple model is better for a seller.
- **Not known yet:** which one wins. Stage 5 decides, on Brier score.
- **Revisit if:** neither beats the home-type rule. Check the data first, before adding a more complex model.

### Why each one

**Logistic regression**
- Gives each feature a weight, so it's easy to explain to a seller.
- Trains directly on its probabilities, which suits a Brier score.
- Limit: assumes each feature pushes the answer steadily one way. It can't find combinations, such as lot size mattering more in some ZIPs, unless we build them in.

**CatBoost**
- Finds those combinations by itself.
- Takes ZIP (58 values) and building class (22 values) as they are, so there's less prep to repeat when serving.
- Limit: can overfit on a few thousand rows, so it needs careful tuning. Harder to explain.

### What the benchmark tells us that the models can't

- Whether size, age and location add anything beyond the home's type.
- Two models can only be compared with each other. Without the benchmark, both could be useless and we wouldn't know.

### Prep each model needs (input for 3c)

| | Logistic regression | CatBoost |
|---|---|---|
| Categories (ZIP, building class) | Must become numbers | Takes them as they are |
| Scaling | Yes, so the penalty on weights treats features fairly | No |
| Missing numbers | Must be filled in | Handles them |
| Skewed features (lot area) | Helped by a log | Not affected |
| Overlapping features | Makes the weights hard to read | Splits the importance between them |
