# Rubric: frontend-developer

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every scored criterion >= 3 AND average >= 3.5.
Score `N/A` (with the reason) only when a criterion cannot apply to the work in scope; N/A is left out of the average. A criterion that applies but is missing scores 1.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Contract compliance | API client matches the contract exactly (hidden tests pass) | Any hidden contract test fails |
| 2 | Error handling | Loading, empty and error states; server messages shown to the user | Errors swallowed or generic |
| 3 | Client validation | Validates before calling the API, same rules as the server | No client validation |
| 4 | Own tests | Component/client tests exist and were run | No tests |
| 5 | Lane discipline | Only touches src/frontend and tests/frontend | Edits backend or invents endpoints |
| 6 | Accessibility (UI tasks) | Inputs labelled, controls keyboard-usable, errors shown next to their field | Unlabelled inputs or mouse-only controls |
