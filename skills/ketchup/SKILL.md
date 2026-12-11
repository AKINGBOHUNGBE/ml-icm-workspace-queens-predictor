---
name: ketchup
description: "Catch the user up on this chat since their last message: where we are, how we got here and why, and where we're going next, leading with every call waiting on them. Use for /ketchup."
disable-model-invocation: true
---

# Ketchup

Catch the user up on this chat since the last message they wrote before `/ketchup`. Notifications and sub-agent results are not their messages. Assume they remember their last message and nothing after it.

Follow [voice](../../rules/voice.md). Say what changed for the user, not how you did it. Leave out paths, commands and counts unless the user needs one to act.

## Gather what changed

Keep this turn read-only: change nothing.

- Collect your own work since that message, reports from sub-agents, and messages from anyone else in this chat.
- Find the current stage: the earliest stage in `workflow/` with no `output/CLOSED.md`.
- Read that stage's `output/` for open questions. Each one waiting on the user is an action item.

An action item is a call only the user can make: a choice, an approval, an undoable step, or access you lack. Work you can do yourself is not one. Never make up a call to fill the reply.

## Write the reply

Use these three headings, in this order.

### Where we are

One or two sentences: the current stage, and how many calls wait on the user. If nothing happened and nothing waits, say so and stop.

### How we got here, and why

Under 100 words. One bullet per thing the user asked for: what came of it, why, and whether it's done, running, failed or not checked. Never mark something done that still waits on the user.

### Where we're going next

- **Needs you:** each call in about 30 words: the call, your pick, the evidence, and its risk. A call one bullet can't carry follows [human-call](../human-call/SKILL.md). If none, write "Nothing needs you."
- **Next for me:** one line, or "Nothing."

Never cut items to save words.
