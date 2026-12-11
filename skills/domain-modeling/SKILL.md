---
name: domain-modeling
description: Build and sharpen a project's domain model. Use when discussing project terminology, writing or editing GLOSSARY.md, or recording a decision.
---

# Domain Modeling

Actively build and sharpen the project's domain model as you design. This is the *active* discipline: challenging terms, inventing edge-case scenarios, and writing the glossary and decisions down the moment they crystallise. (Merely *reading* `GLOSSARY.md` for vocabulary is not this skill: that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)

## Where things go in this workspace

- **Terms:** `GLOSSARY.md` at the repo root. One glossary per project.
- **Decisions:** the `output/` of the stage that owns the decision, in the format in [DECISION-FORMAT.md](./DECISION-FORMAT.md). Not in a separate `docs/adr/` folder.

Create entries lazily: only when you have something to write.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `GLOSSARY.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with the data and code

When the user states how something works, check whether the data or code agrees. If you find a contradiction, surface it: "The data has several sales per lot, but you just said each lot sells once. Which is right?"

### Update GLOSSARY.md inline

When a term is resolved, update `GLOSSARY.md` right there. Don't batch these up: capture them as they happen. Use the format in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md).

`GLOSSARY.md` should be totally devoid of implementation details. Do not treat `GLOSSARY.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

Only project-specific words belong in it. General ML terms (EDA, PSI, stratify…) never go in.

### Record decisions where they belong

When a decision is made, write it in the owning stage's `output/` using [DECISION-FORMAT.md](./DECISION-FORMAT.md). Keep it short.
