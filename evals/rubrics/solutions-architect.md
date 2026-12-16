# Rubric: solutions-architect

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every scored criterion >= 3 AND average >= 3.5.
Score `N/A` (with the reason) only when a criterion cannot apply to the work in scope; N/A is left out of the average. A criterion that applies but is missing scores 1.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Requirements traceability | Every acceptance criterion maps to a component | Any criterion unmapped |
| 2 | Contract precision | Every endpoint has method, path, typed request/response and error codes | Untyped fields or missing error responses |
| 3 | Fit to scope | Simplest design that meets the requirements; no invented features | Adds features or heavy infra the PM didn't ask for |
| 4 | Decisions justified | Each decision has a reason; alternatives considered | Decisions with no reasons |
| 5 | Risk awareness | Real risks named with mitigations | 'No risks' or risks without mitigations |
