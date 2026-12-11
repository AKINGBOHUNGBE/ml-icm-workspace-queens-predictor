---
name: decision-ladder
description: "Lay out one pending decision as the 12-part ladder the human can answer from the reply alone. Use for /decision-ladder."
argument-hint: "Which decision?"
disable-model-invocation: true
---

Take the decision the human names, or else the most important call waiting on them in this chat, and lay it out in the 12 parts of [human-call](../human-call/SKILL.md)'s "The full 12 parts" section. The 12 parts live only in human-call, so the two can't drift apart.

Follow [voice](../../rules/voice.md).

One decision per ladder. If several wait, give the most important one and list the others in one line each at the end.
