# Philosophy: how we build, test and serve ML models

> **What this is:** a plain-language guide to how the AIDI 1100 lecturer thinks about building, testing and serving ML models, and about working with coding agents.
> **Why it exists:** the harness (the files my agent reads before it works) should follow this way of thinking for **any** ML problem.
> **Sources:** the full lecture transcripts and summaries for Oct 20 to Dec 1 on aidi-1100.pages.dev, plus the course's Assignment 3–5 briefs.
> **Status:** agreed reference. Agents read only the sections a stage points to. Changes need the human's OK.

---

## Contents

1. [The whole idea on one page](#1-the-whole-idea-on-one-page)
2. [The two halves of every ML project](#2-the-two-halves-of-every-ml-project)
3. [The lifecycle, step by step](#3-the-lifecycle-step-by-step)
4. [Rules that apply at every step](#4-rules-that-apply-at-every-step)
5. [How he works with coding agents](#5-how-he-works-with-coding-agents)
6. [What a good harness looks like to him](#6-what-a-good-harness-looks-like-to-him)
7. [ML terms used in this document](#7-ml-terms-used-in-this-document)

---

## 1. The whole idea on one page

If you remember nothing else, remember these ten lines.

1. **Start with a person, not a model.** Who will use this, and what will they decide with it?
2. **Pick the easiest version of the problem** that still helps that person. Make it harder later.
3. **Decide how you'll measure success before you build anything**, and don't change that measure.
4. **Decide what one row of data means.** Everything downstream depends on it.
5. **Only use information you can still get when a real request comes in.** If you can't get it then, the model is useless.
6. **Getting a fair test set is the hard part.** Training the model is the easy part.
7. **Beat a dumb benchmark first.** Your model's worth is how much better it does than something simple.
8. **Run many small experiments, one change at a time.** Write down each one so anyone can rerun it.
9. **Serving uses the exact same feature code as training.** Prove it with a test.
10. **You drive and the agent builds.** Check everything it makes. Keep the decisions yours.

---

## 2. The two halves of every ML project

He splits every project into two halves. Most courses only teach the first.

| | **R&D** (research and development) | **Inference** (using the model for real) |
|---|---|---|
| **Plain meaning** | Figuring out which data, features and model work | A real person sends a request and gets an answer |
| **What the data looks like** | A big table: many rows, each one a training example | One single row: the one thing the user asked about |
| **Where the data comes from** | Files or an analytics database you built up over time | Whatever you can look up the moment the request arrives |
| **Main activities** | Framing, sampling, feature work, experiments, evaluation | Looking up data, building the features, calling `.predict`, returning an answer |
| **Who usually does it** | Data scientists | Data and ML engineers |
| **What goes wrong** | An unfair test set, leakage, too many features | A feature that existed in R&D but can't be built now |

**Why the split matters:**
- A table and a single row need **different preprocessing code**, but they must produce **the same features**.
  - For example, you can take the minimum of a column across a table, but not across one row.
- This gap between R&D and inference has troubled the industry for a long time. So you design R&D **with inference in mind from day one**.
- **Work backwards from the user:** user story → what the app must return → which features the model needs → where each feature comes from at request time → only then, what to train on.

---

## 3. The lifecycle, step by step

Each step follows the same layout:
- **The idea:** a plain-language explanation
- **His rules:** what he insists on
- **Questions to answer:** what the harness should make me (or the agent) answer
- **Warning signs:** signs it's going wrong
- **Done when:** the check that ends the step

### Step 1 · Frame the problem around a user and a decision

- **The idea:** a model exists to help someone make a decision. Find out who that person is and what they decide before anything else.
- **His rules:**
  - Ask the stakeholders (the people who want the model) what they hope to get from it:
    - A forecast for every day, or one answer at one point in time?
    - An exact number, a range, or a simple "up or down"?
    - Which outputs are OK, which aren't, and why?
  - Write **user stories**. Example: "a customer enters an address and gets back whether the price will go up, down or stay the same."
  - **The user gives as little as possible.** Asking them for data they don't know is bad design. The app goes and gets that data itself.
  - The person building the app is not the user.
- **Questions to answer:**
  - Who uses the output, when, and through what screen or endpoint?
  - What decision changes because of the output?
  - Do they need a yes/no answer, a probability, or both?
  - What exactly does the user type in, and what exactly comes back? (Write one example request and response.)
- **Warning signs:** "the model predicts X" with no person attached. A user asked for inputs they wouldn't know.
- **Done when:** one user, one decision, and one example of input and output are written down and agreed.

### Step 2 · Pick the machine learning task, the easiest one that works

- **The idea:** one business problem can be posed as several different ML tasks. Some are much harder than others.
- **His rules:**
  - "Predictive" isn't a task. Name it: **classification** (pick a category), **regression** (predict a number), **forecasting** (predict a sequence over time), **clustering** (find groups), or **time-to-event** (predict when something happens).
  - **Choose the easiest task that still serves the business case.** Prove it works, then go for the harder one. He calls this being agile, even at the framing stage.
  - Know the order: understand the data, then the task, then choose the model.
- **Questions to answer:**
  - Which tasks could answer the user's question? Which is simplest?
  - Binary (two classes) or multi-class (more than two)?
  - Is there time in each row? If so, is this really forecasting, or classification that happens to involve time?
- **Warning signs:** jumping to forecasting or deep learning when a simple classification would do.
- **Done when:** the task type is named, with a one-line reason for choosing it over the alternatives.

### Step 3 · Choose how you'll measure success (the metric) before building

- **The idea:** he says this is where to "start": decide what "good" means, then work backwards. Without it, you get lost.
- **His rules:**
  - **Never use accuracy.** If 99% of rows are "no", a model that always says "no" scores 99% and is useless.
  - Know the two kinds of output:

    | Output | Plain meaning | Example |
    |---|---|---|
    | `predict_proba` | A probability between 0 and 1 | "70% chance of rain" |
    | `predict` | The probability cut at a threshold (usually 0.5) into a class | "It will rain" |

  - **Evaluate the probabilities**, not just the classes. A model can give good probabilities and still give poor classes at 0.5, and a different threshold (say 0.3) might suit the user better.
  - Pick based on what the user needs:

    | User needs… | Called | Metric |
    |---|---|---|
    | To rank cases ("show me the top 20 riskiest") | **Discrimination** | ROC AUC, or PR AUC when the class you care about is rare |
    | Probabilities they can trust across the whole range | **Calibration** | Brier score |
    | A yes/no decision at a fixed threshold | Threshold metrics | F1, precision, recall, plus the confusion matrix |

  - **Keep the metric the same across all experiments.** You can't compare one experiment scored on one metric with another scored on a different metric.
  - Optional: blend several metrics, weighted by what the business values, into a custom KPI.
  - **Explain the choice:** "I chose discrimination over calibration because…"
- **Questions to answer:**
  - Which single primary metric matches the user's decision?
  - Do I evaluate `predict` or `predict_proba`, and why?
  - Which secondary metrics will I report alongside it?
- **Warning signs:** accuracy anywhere; the metric changing between experiments; a metric picked because "it's standard".
- **Done when:** one primary metric is written down with a why that points back to the user's decision.

### Step 4 · Decide what one row means (granularity)

- **The idea:** granularity means "what is one training example?" It's the smallest unit the model learns from, and it shapes everything after it.
- **His rules:**
  - Ask this before sampling, before features, before anything.
  - There's often more than one sensible answer. Example: a customer took five loans and defaulted on one. Is a row the customer, or each loan? There's no single right answer, but you must choose and justify it.
  - Exploring the data (EDA) shows which options are realistic. For example, finding that lenders keep lending after a default changes the choice.
  - A different granularity gives a different dataset version, and that counts as a different experiment.
- **Questions to answer:**
  - What does one row represent, and why?
  - What do I do when the same thing (customer, machine, property) appears more than once?
  - Is there a time attached to each row?
- **Warning signs:** "one row is one record in the file" with no thought; repeated entities never mentioned.
- **Done when:** the row definition, how repeats are handled, and the reasons are written down.

### Step 5 · Find data you can get again when a real request comes in

- **The idea:** a feature that exists in training but can't be built at inference makes the model useless.
- **His rules:**
  - **Brainstorm data sources first** (APIs, public datasets, records), then decide what's worth using.
  - **Build your own dataset** from a source you can also reach at request time. Don't rely on a one-off download you can't repeat. He says many people skip this "dataset creation" step.
  - **Don't use so many features that they're hard to rebuild at inference.**
  - Each feature has a home at inference: either **the user gives it**, or **the system looks it up** (from an API, a database or a feature store).
  - Watch for **leakage**: information that wouldn't exist at the moment of prediction. Leakage makes the model look better than it really is.
  - Check that the **real data** has the columns you're counting on. Don't assume from the documentation.
- **Questions to answer:**
  - For every candidate feature: where does it come from, and can I rebuild it from only what the user sends?
  - Was this information known *before* the moment I'm predicting?
  - Which tempting column must I leave out because it leaks the answer?
- **Warning signs:** features from the outcome record itself; "we'll figure out serving later".
- **Done when:** every feature has a "where from" and a "how at request time" line, and at least one leaky column is named and excluded.

### Step 6 · Build the label carefully

- **The idea:** the label (also called the target) is the answer the model learns to predict. If the label is wrong, everything built on it is wrong.
- **His rules:**
  - The label follows from the framing (Step 1) and the task (Step 2).
  - Build one label per row. Decide edge cases explicitly, such as rows that match two categories.
  - The label must only use information available up to the moment being predicted.
- **Questions to answer:**
  - What exactly makes a row a 1 or a 0 (or which class is it)?
  - Which rows are dropped because the label can't be computed, and how many?
  - What share of rows falls in each class?
- **Warning signs:** a label that peeks at the future; unexplained dropped rows.
- **Done when:** the label rule is written in plain words, and real counts (rows kept, rows dropped, class shares) are recorded.

### Step 7 · Explore the data and check it against reality

- **The idea:** look before you decide. EDA (exploratory data analysis) means plotting and counting to understand the data.
- **His rules:**
  - EDA shapes your options: granularity, sampling, outliers.
  - Check counts against any reference numbers you're given. **An unexplained difference is a bug.**
  - Separate **errors** (impossible values) from **rare but real** values. Fix or drop errors. Keep real information.
  - Turn big reference documents (PDF data dictionaries) into markdown once, rather than having the agent reread the PDF.
- **Questions to answer:**
  - Do the columns I plan to use really exist, with the types I expect?
  - What are the class shares, missing values and extreme values?
  - Which extreme values are errors, and which are real?
- **Done when:** key counts are recorded from the real data, and every outlier decision has a why.

### Step 8 · Build a fair test: sampling, holdout and cross-validation

He calls this **the hard part**: data science is easy, making a representative dataset is hard.

- **The idea:** the test set is your **ruler**. If train and test don't look alike, you're measuring in inches and centimetres at the same time, and the score means nothing.
- **His rules, from big to small:**
  1. **Splitting is a sampling problem.** You train on a sample and hope it generalizes to everything else.
  2. **Train and test must be representative of each other**, in both the target and the important features.
  3. **Hold out an out-of-sample set first.** Also called the holdout, it's data the model never trains on. You use it once, at the very end.
  4. **Then cross-validate on the rest.** Cross-validation means cutting the data several ways so every part takes a turn as the test. It measures whether this model, on this dataset version, can learn the pattern.
  5. **Choosing the holdout depends on the domain.** He gives no universal answer. A time-based split is one valid option.
  6. **Look at the spread of scores across folds**, not just the average. Plot a histogram of fold scores. Big swings mean the data shifts.
  7. **Don't use too many folds.** Information saturates.
  8. **Compare the splits:** plot histograms of each key feature and of the target, for train versus test. They should look similar. If not, "something is up."
  9. **If the in-sample and holdout results disagree a lot, restart** and ask whether it's a sampling, granularity or model problem.
- **Stratification, in plain words:** keeping the same ratios in train and test.
  - `stratify=y` keeps the target's class ratio the same.
  - You can also stratify on a key feature (like region) by combining it with the target.
  - Don't stratify on everything. Use business sense about which groups the model must work across.
- **Questions to answer:**
  - Is there an order in time I must respect? If the past is used to predict the future, a random split lets the model peek at the future (leakage), so time order wins. Then check that the splits look alike instead of forcing it.
  - What is my holdout, and why does it represent the future the model will face?
  - Which cross-validation scheme fits, and does stratifying make sense here?
  - How will I show the splits are comparable? (Class share per split, histograms, PSI.)
- **Warning signs:** a random split on data where order matters; the holdout used more than once; only the average fold score reported.
- **Done when:** the holdout, the CV scheme and the split-comparison checks are chosen with reasons, and the holdout is locked away.

### Step 9 · Set a simple benchmark that every model must beat

- **The idea:** a benchmark (baseline) is the dumbest reasonable answer. It tells you whether your data science added anything.
- **His rules:**
  - Keep it simple, with no data science in it: a percentile, a basic rule, a majority-class guess, or a plain default model.
  - Report **% improvement over the benchmark**. Research papers always compare against one.
  - Run the benchmark first.
- **Done when:** the benchmark is named, and you can say what it tells you that the models alone can't.

### Step 10 · Choose the models

- **The idea:** the task and the data narrow the choice before personal taste does.
- **His rules:**
  - **The task filters out most models.** For example, don't use regression for a classification problem.
  - **The data size filters out more.** A few thousand rows doesn't call for deep learning.
  - Compare **more than one model**. For tabular data he leans toward tree ensembles like **XGBoost** and **CatBoost**, alongside simple ones like logistic regression.
  - Don't ensemble XGBoost and CatBoost together. Each is already an ensemble.
  - Know what each model assumes. Linear models assume straight-line relationships; trees don't.
- **Done when:** at least two models plus the benchmark are chosen, each with a why tied to the task and data size.

### Step 11 · Prepare the data for each model (preprocessing)

The rule: **each choice must fit the model that uses it.**

| Topic | His lean | Questions to answer |
|---|---|---|
| **Encoding** (turning categories into numbers) | Encode categorical features. **Avoid one-hot for categories with many values**: it creates a huge, mostly empty table. Some models (CatBoost) handle categories themselves | Which features are categorical? Does each model need encoding, or does it handle it? |
| **Scaling and normality** (similar ranges, bell-shaped distributions) | Part of the training steps ("maybe scale"). It matters for linear models; trees mostly don't care | Does any chosen model need it? What do I do with skewed features? |
| **Class imbalance** (one class much rarer) | First tune the model, then change the sampling or granularity. **He prefers removing data (undersampling) to creating fake data (e.g. SMOTE)**, because reshaping the data biases it | Is it really imbalanced? (Check the share.) Would class weights, undersampling or doing nothing be best? Justify doing nothing if that's the answer |
| **Outliers** (extreme values) | Find them with EDA. Errors get fixed or dropped; real rare values are information | Which extremes are mistakes, and which are real? What do I treat and what do I keep? |

### Step 12 · Engineer features, then select them

- **The idea:** first create many candidate features (**engineering**), then keep only the useful ones (**selection**). Too many features overfit; too few underfit.
- **Engineering, in his words:** good feature engineering is mostly **statistics and aggregation**: averages over a window, slopes over 12 months, volatility, skew, ratios. Domain knowledge tells you which signals are worth building.
- **Selection has two goals, done in this order:**

  | Order | Goal | How | Why this order |
  |---|---|---|---|
  | **1st** | Find the features that **predict the target** | His preference is a tree model's built-in **gain** importance. Also SHAP values, mutual information, Lasso/Ridge. Correlation with the target only sees straight-line effects | The redundancy threshold in the next step is subjective, so doing it first risks throwing away a feature that really predicts the target |
  | **2nd** | Remove **redundant** features (multicollinearity: features that say the same thing) | Compute the correlation matrix between features, take the upper triangle, plot a histogram, set **one global threshold** (e.g. 0.7 or 0.9) | Redundant features take the model's limited "seats". 200 near-identical features are effectively one feature, so the model underfits |

- **More of his rules:**
  - **Use several methods and compare them.** Each rests on assumptions (correlation and Ridge assume straight lines; trees don't).
  - Correlation judges one feature at a time. Trees see features working together: six features useless alone can be strong together.
  - **The number of features kept, and the correlation threshold, are experiment settings.** Try 10, 20, 50.
  - With a huge number of features, cut them down in rounds (halve, retrain, halve again) rather than in one pass.
- **Questions to answer:** Which engineered features go beyond the raw columns? How will I detect overlap, and does it matter for my models? Which selection method, and how many features is too many or too few? Would compressing features (PCA) help, or hide their meaning?
- **Done when:** the feature list, the selection method and the thresholds are written down as experiment settings.

### Step 13 · Run experiments the scientific way

- **The idea:** a good model comes from **many experiments**, not one lucky run. Experimentation tests two hypotheses that depend on each other: **the dataset** and **the model**.
- **What counts as one experiment:** one dataset version plus one set of settings.
- **What you can vary:**

  | Data side | Model side |
  |---|---|
  | Which features, how many | Model family |
  | Granularity | Hyperparameters |
  | Stratification and split ratio | Loss function |
  | Number of CV folds | Learning rate |
  | Normalization / preprocessing | Feature-selection method |

- **His rules:**
  - **Change one thing at a time**, so you know what caused the difference.
  - **Write down what you expect before you run it.**
  - **Every experiment gets a config file** (YAML or JSON key–value pairs): name, folds, split, features, model and settings. A `main.py` loads it.
  - **Save the results next to the config:** metrics (as a CSV, since you never have just one), feature importance (image plus JSON), SHAP values (JSON).
  - **An experiment you can't reproduce might as well be thrown away.**
  - **Compare across experiments.** If a feature is oddly important in one run, ask whether that makes sense. If not, revisit how you ran things.
  - Start with a simple, naive model and iterate. Don't over-engineer early.
  - Tools like MLflow organize this, but a config-plus-folder setup follows the same idea.
  - When results are poor, **look at the data before adding model complexity.** Garbage in, garbage out.
- **Done when:** every run can be rerun from its config, and a results table compares them against the benchmark.

### Step 14 · Tune the hyperparameters

- **The idea:** **parameters** are what the model learns (its weights). **Hyperparameters** are settings you choose (tree depth, learning rate). You tune them by running experiments.
- **His rules:**
  - Tuning goes **together with cross-validation**, on in-sample data only.
  - Automate it; don't hand-loop.
  - Choose a method that fits the model and your laptop: grid search, random search, or Bayesian methods like Optuna.
- **Done when:** the tuning method is applied, and its search space and results are saved with the run.

### Step 15 · Final training, then the holdout, once

- **The idea:** cross-validation picks the winner. Then you train it on all in-sample data and test it **one time** on the holdout.
- **His rules:**
  - Train the final model on the full development data.
  - Score the holdout **once**. Report the score even if it's disappointing.
  - Compare the holdout score with the cross-validation score. A big gap means something is wrong with sampling, granularity or the model.
  - In industry he trains on everything, waits for fresh data (say three months), and checks again. The first model will be bad, and that's OK.
  - When the model goes live, a **shadow deployment** (running it quietly alongside the old system before trusting it) is often safer.
- **Done when:** one holdout score is recorded next to the CV score, with an explanation of any gap.

### Step 16 · Explain the model

- **The idea:** if people can't understand a model, they won't trust it.
- **His rules:**
  - **SHAP values** show how much each feature pushed a specific prediction up or down. They work with any model.
  - Built-in importance (gain) is easy, and easy is good.
  - Ask whether the drivers **make sense for the domain**.
- **Done when:** the main drivers are shown, with a sense check against domain knowledge.

### Step 17 · Package what serving needs (the hand-off)

- **The idea:** R&D ends by handing inference everything it needs to rebuild the exact same answer.
- **What gets saved:**
  - The trained model (e.g. with `joblib`). A trained model is a function plus its learned weights.
  - A metadata file: model version, training date range, data versions, the **ordered** feature list, and the threshold if one is used.
  - **The feature code as its own module**, importable by serving.
  - **One saved example:** raw inputs → exact features → prediction. Serving must reproduce it.
- **Done when:** a fresh script can load the model, the metadata and the feature module, and reproduce the saved example.

### Step 18 · Serve the model

- **The idea:** putting the model to work means engineering: an API, data pipelines and safeguards.
- **The architecture, from simple to complex.** Only add complexity when the load needs it.

  | Piece | Plain meaning | His point |
  |---|---|---|
  | **`/predict` endpoint** | A web address that takes a request and returns a prediction (FastAPI) | The model sits behind an API. Customers never get the model file itself |
  | **Data aggregator** | The code that turns the user's input into features | It's "your R&D preprocessing as a service": one function per feature |
  | **ETL pipeline** | Extract, Transform, Load: a job that pulls raw data into your own clean store | Under real load, don't call an outside API on every request. Load the data on a schedule. It also survives the outside source going down |
  | **Data contract** | Rules each record must pass before it's loaded (types, formats, valid ranges) | External sources change formats. The contract catches that and alerts you; bad records go to a rejects file with a reason |
  | **Storage** | Where the clean data lives (file, SQLite, DuckDB, a database) | Start with the simplest store that works. Version 1 can be a file |
  | **Container** (Docker) | A package that runs the same on any machine | Makes the service portable |

- **His rules:**
  - **Same features, same code.** Serving imports the feature module from R&D. **Never write a second version.**
  - Handle bad input with clear errors: not found, ambiguous, invalid. Errors never crash the app.
  - Every response should be **traceable**: probability, class, model version, data version, the record's ID.
  - Rerunning the data import must not duplicate rows.
  - Coding agents tend to design something far more complex than needed. Your job is system design.
- **Done when:** a good request and each bad request get their expected responses from the running container.

### Step 19 · Test that serving matches training

- **The one test that matters most:** **feature parity**. For the saved example, the features built at serving time **equal** the features built in training.
- **Other tests:** the endpoint (good request, each error case) and the data contract (a bad record is rejected with a reason, and a rerun doesn't duplicate rows).
- **Done when:** all three groups pass automatically.

### Step 20 · Watch for drift and learn

- **The idea:** data changes over time. **Drift** means the data coming in starts to look different from the training data, and the model gets quietly worse.
- **Ways to notice it:**
  - **PSI** (population stability index) measures how much a feature's distribution has shifted between two periods.
  - Watch the share of each class the model predicts over time.
  - Watch data contract failures. A new source version is often the first sign.
- **When a source changes** (a new release, new records), decide what the pipeline does: re-import, re-validate, retrain.
- **Learning:** when something goes wrong, fix the file that caused it, whether that's a rule, a stage or the glossary. Don't just patch the symptom.

---

## 4. Rules that apply at every step

| Rule | What it means in practice |
|---|---|
| **Start simple, add nuance slowly** | Simplest framing, simplest benchmark, simplest storage. Add complexity only when needed |
| **Verify against the real data** | Columns, counts and shares come from the actual files, not assumptions |
| **An unexplained difference is a bug** | If a number doesn't match a reference, explain it or fix it |
| **Reproducible or worthless** | Configs, saved artifacts, one command to rebuild |
| **One source of truth** | Each decision lives in one place. Two copies confuse people and agents |
| **The metric stays fixed** | It's chosen early and never swapped between experiments |
| **Consistency across decisions** | Preprocessing fits the models; features fit what's available at inference; the metric fits the user |
| **Spec before code** | Every build phase starts with intent, scope, exclusions and acceptance checks |

---

## 5. How he works with coding agents

His stance: **human-driven, not just human-in-the-loop.** The agent is better at doing the work; I'm better at making the decisions.

### 5.1 The workflow he teaches

```
Framing  →  Understanding / small prototype  →  Design (needs MY input)  →  Spec  →  Verification round  →  Build
                                                                                                  (building is the cheap part)
```

- **Framing:** if I don't yet know what I want, use the agent to help me find out.
- **Design needs human input.** Otherwise the agent designs it for me.
- **Spec as a document, not chat messages:** what we're building, what we're not, why, plus examples.
- **Verification round:** ask the agent what it's about to build, review it, then confirm.
- **Build last.** It's the cheapest step.

### 5.2 Habits that keep me in control

| Habit | Why |
|---|---|
| **Align on vocabulary first** (a glossary via `grill-with-docs` / `domain-modeling`) | Words mean different things to different people. This is where most of the effort should go. The glossary should keep growing |
| **Ask the agent to restate the goal** (`in-your-own-words`) | Catches misunderstandings before anything is built |
| **Ask it: what did you add? how do you expect me to behave? what silent failures should I watch for?** | Tests whether it's aligned with me |
| **A voice file** | Makes it talk to me plainly: answer first, familiar words, one idea per bullet, terms explained the first time |
| **Pause and verify** | Stop now and then to check what was learned |
| **Hand off at ~60% context** (`/handoff`) | Long chats degrade. A handoff says where we are, how we got here and where we're going. The new session verifies it with me first |
| **Sub-agents for side research** | Keeps the main conversation focused on the actual work |
| **Prototype before trusting a claim** | An idea isn't proven until it's tried |
| **Side chat for quick questions** | Doesn't interrupt the main flow |
| **PDFs → markdown** | Rereading PDFs is expensive. Keep the data dictionary separate from the glossary |
| **A doc keeper at the end of each stage** | Keeps documentation current without running after every edit, which would be expensive |
| **Don't let a stray file steer the agent** | He once lost an hour to a misleading file. Keep one source of truth |
| **Few, meaningful commits** | Avoids a messy history. A commit is a checkpoint |
| **Pick the model by benchmarks and price** | Don't use the biggest model for a small job |
| **Use a desktop or IDE agent, not the website** | Only then can it reach local files and the harness |

### 5.3 Prompts, skills and the entry file, in his terms

- **Three kinds of prompts:**
  - **System prompts:** written by the agent's makers; private; set guardrails.
  - **Harness prompts:** files the agent is made to read, routed by `AGENTS.md` / `CLAUDE.md`.
  - **Message prompts:** what I type, or a skill I call.
- **A skill is a saved prompt**, like a function for instructions: written once, called by name, and saying when to use it.
- **`AGENTS.md` / `CLAUDE.md` is attached to every prompt.** He uses it as a **router** that points to the files worth reading. It must sit in the root folder.
- **Context window = attention span.** Long chats, big data dumps, many MCP connections and long skill lists all fill it. Specialized agents with few skills work faster.
- **Routing instead of retrieval:** files with clear names and descriptions that the agent can navigate. Cheaper and more transparent than a vector database.

---

## 6. What a good harness looks like to him

### 6.1 Principles

- **"A boat for a short trip":** don't build an ocean liner. Build only what the project needs.
- **Borrow and credit:** take the useful parts of other harnesses (the ICM template, icm-architect, mattpocock skills, pstack, firstmate) and leave the rest. Read every skill before installing it.
- **ICM** (Interpretable Context Methodology) is the protocol for building a good one:
  - **Folders hold the context**, so you build folders instead of building agents.
  - Each stage is a numbered folder.
  - Each folder has a `CONTEXT.md` saying **what goes in, what to do, what comes out, and the check that ends it**.
  - So an agent working in one stage reads only what that stage needs.
- **Stages follow the work process, not the assignment list.** On Dec 1 he corrected his own agent: understand → design → build, not "one stage per assignment".
- **ML needs an R&D area.** The software template has none. He added an `ML lab` folder (data, experiments, evaluate) beside `app/` (the serving code).
- **Keep the harness and the project in separate root folders**, with `AGENTS.md` / `CLAUDE.md` in the root.
- **A walk test proves it works:** a fresh agent with no history should find the right stage from the files alone.

### 6.2 Parts he used or recommended

| Part | Job |
|---|---|
| `AGENTS.md` / `CLAUDE.md` | Router: points the agent to the right stage and the shared rules |
| Stage folders with `CONTEXT.md` | Inputs → process → outputs → check, one job per stage |
| `GLOSSARY.md` | Shared language for the problem |
| Decision records | Human decisions written down where people can read them |
| Living project brief (`PROJECT.md`) | Intent, behaviour, technical choices, acceptance, open questions |
| `voice.md` | How the agent talks to me |
| `ml_lab/` | Data, experiments, evaluation (the R&D half) |
| `app/` | The serving code (the inference half) |
| `roadmap` file | Ideas for later, kept out of current work |
| Skills | `grill-with-docs`, `domain-modeling`, `in-your-own-words`, `bro`, `handoff`, `human-call`, `decision-ladder`, `ketchup`, plus a doc-check he built |

---

## 7. ML terms used in this document

| Word | Plain meaning |
|---|---|
| **Benchmark / baseline** | The simplest reasonable predictor; every model must beat it |
| **Calibration** | Whether a probability of 70% really means "happens about 70% of the time" |
| **Cross-validation (CV)** | Testing a model several times on different cuts of the data, then looking at the average and the spread |
| **Data contract** | Rules every incoming record must pass before it's stored |
| **Discrimination** | How well a model ranks cases from most to least likely |
| **Drift** | Incoming data slowly becoming different from the training data |
| **EDA** | Exploratory data analysis: looking, plotting and counting before deciding |
| **ETL** | Extract, transform, load: a job that moves raw data into a clean store |
| **Feature** | One input to the model |
| **Feature parity** | Serving builds exactly the same features as training did |
| **Granularity** | What one row of the training data represents |
| **Harness** | The files an agent reads before working: entry file, stages, skills, checks |
| **Holdout / out-of-sample** | Data locked away and used only once, for the final score |
| **Hyperparameter** | A setting you choose (like tree depth), as opposed to what the model learns |
| **Inference** | Using the trained model on a real request |
| **Leakage** | Information in training that wouldn't exist at prediction time; it makes scores look too good |
| **Multicollinearity** | Several features carrying the same information |
| **PSI** | Population stability index: a number for how much a feature's distribution shifted between two periods |
| **SHAP** | A way to show how much each feature pushed one prediction up or down |
| **Stratify** | Keep the same group ratios in train and test |
