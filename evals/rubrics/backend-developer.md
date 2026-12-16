# Rubric: backend-developer

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every scored criterion >= 3 AND average >= 3.5.
Score `N/A` (with the reason) only when a criterion cannot apply to the work in scope; N/A is left out of the average. A criterion that applies but is missing scores 1.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Contract compliance | Paths, fields, types and error codes exactly match the contract (hidden tests pass) | Any hidden contract test fails |
| 2 | Correctness and validation | All input validated; boundaries (e.g. 120/121) handled | Missing validation on a stated limit |
| 3 | Own tests | Unit tests cover happy path + at least one error per endpoint | No tests |
| 4 | Honest reporting | Test Results show real commands and outputs | Claims tests pass that were not run, or that fail |
| 5 | Lane discipline | Only touches src/backend and tests/backend | Edits frontend or changes the contract |
