# 7 · Serve

```yaml
stage: 7-serve
job: Answer real requests with the packaged model, building features exactly as training did.
reads:
  - workflow/6-final-test/output/package/
  - workflow/2-understand-data/output/data-notes.md
  - workflow/3-design/3e-tune-explain/output/tune-explain.md
rules:
  - rules/ml-rules.md → 5 (request-time features), 14 (one feature module)
  - rules/working-rules.md → Testing
writes:
  - output/spec.md   # intent, scope, exclusions, good and bad requests with exact responses
  - output/app/      # import job, data rules, lookup, endpoint, tests, Dockerfile
steps:
  - Write spec.md and wait for the human's OK.
  - Build the import - defined schema, data rules, rejects saved with a reason, rerun adds no duplicates.
  - Build request → lookup → package's feature module → predict.
  - Build the endpoint - clear errors, and responses that say which model and data they used.
  - Write tests - parity first, then the endpoint and the data rules.
  - Run it all in a container.
ask_you:
  - the spec
  - where the clean data is stored
  - how each bad request is answered
done_when:
  - parity, endpoint and data-rule tests pass inside the container
never:
  - write a second version of the feature code
  - let a record that breaks the data rules reach clean data
  - crash on a bad request
next: done; drift checks follow the 3e plan
```

## Why this stage exists
- A model only helps when it answers real requests, and it must build features exactly as it did in training.
- The parity test is the proof that it does.

## More detail
- PHILOSOPHY.md → Steps 18–20
