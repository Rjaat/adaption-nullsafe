# results/

Gitignored except this file. Expected contents after evaluation:

```text
REPORT.md                     base vs tuned, both test files, delta table
base_test.report.json         scorer output for the base model
base_traps.report.json
tuned_test.report.json
tuned_traps.report.json
base_test.jsonl               raw predictions (ids + output)
tuned_test.jsonl
```

`REPORT.md` is the file that feeds `docs/MODEL-CARD.md` and `docs/SUBMISSION.md`.
Always keep the base and tuned rows from the same eval file.
