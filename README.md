# ml-icm-workspace_v2

A harness for building ML models with a coding agent. It takes any ML problem through seven stages, from "who is this for?" to a served model. You make the decisions; the agent does the work and checks it.

Built on the [Interpretable Context Methodology](https://arxiv.org/abs/2603.16021): folders hold the context, so the agent reads only what the current stage needs.

## How to use it

1. Make a copy of this repo for your project.
2. Open it in your coding agent (Claude Code, Codex, Copilot…).
3. Describe your problem and say "start at stage 1".
4. Work stage by stage. Each stage ends with a check you approve.

## What's where

| Path | What it is |
|---|---|
| `AGENTS.md` | Entry file. The agent starts here |
| `CLAUDE.md` | Points Claude Code to `AGENTS.md` |
| `CONTEXT.md` | Map: which stage or file for which job |
| `PHILOSOPHY.md` | Why we work this way (for people; agents read only the parts they need) |
| `GLOSSARY.md` | Agreed project words. Starts empty |
| `rules/` | Rules the agent always follows: voice, working rules, ML rules |
| `skills/` | Skills the agent or you can call |
| `workflow/` | The seven stages. Each has a `CONTEXT.md` (instructions) and an `output/` folder (results) |
| `.claude/skills/` | Small pointers so `/skill-name` works in Claude Code |

## The seven stages

| Stage | Job |
|---|---|
| 1 · Frame | Who is this for, what do they decide, how do we judge success |
| 2 · Understand data | What data we really have, what one row is, how the label is made |
| 3 · Design | Every modelling choice, made before any code (5 substeps) |
| 4 · Build data | Raw data → clean labelled table, with one shared feature module |
| 5 · Experiment | Benchmark first, then small repeatable experiments |
| 6 · Final test | Score the locked test set once, explain it, package the model |
| 7 · Serve | Answer real requests with the same feature code as training |

## Reading a stage

Every `CONTEXT.md` starts with a card that has the same fields in the same order:

`stage · job · reads · rules · writes · steps · ask_you · done_when · never · next`

Read the card and you know what that stage does.

## Commands you type

| Command | When |
|---|---|
| `/decision-ladder` | A decision is hard to answer: lay it out in full |
| `/handoff` | The chat is long: leave a note for a fresh session |
| `/ketchup` | You stepped away: catch up |
| `/bro` | A reply is dense: redo it in plain words |

## Starting a new project from this template

- Empty every `workflow/**/output/` folder (keep its `.gitkeep`).
- Reset `GLOSSARY.md` to its empty "Language" section.

## Credits

Skills come from the [ICM software workspace template](https://github.com/bipin-a/icm-software-workspace-template), [mattpocock/skills](https://github.com/mattpocock/skills) and [pstack](https://github.com/cursor/plugins/tree/main/pstack). All are MIT-licensed. See `skills/CREDITS.md`.
