# Decision format

Decisions live in the `output/` of the stage that owns them. Each one uses this shape:

```md
### {Short title}

- **Decision:** what we chose, in one line.
- **Options considered:** the real alternatives, one line each.
- **Why:** up to 4 bullets.
- **Revisit if:** what new evidence would reopen it.
```

## Rules

- Record real choices only. If there was no alternative, there's nothing to record.
- One home: never copy a decision into another stage. Link to it.
- **When a decision changes** (the backward loop): edit it in place, and add one line, "Changed: {old} → {new}, because {evidence}". Git keeps the history.
