# Rubric: product-manager

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every scored criterion >= 3 AND average >= 3.5.
Score `N/A` (with the reason) only when a criterion cannot apply to the work in scope; N/A is left out of the average. A criterion that applies but is missing scores 1.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Clarity of problem | Problem, user and value stated in plain words | No problem statement, or it is just the feature name |
| 2 | Testable acceptance criteria | Every criterion is numbered (AC1…) and Given/When/Then with concrete values (numbers, messages) | Vague words like 'fast', 'easy', 'secure' with no measure |
| 3 | Coverage | Every user story has >= 1 criterion; edge cases (empty, too long, missing) covered | A user story has no criterion |
| 4 | Scope discipline | Explicit Out of Scope; nothing beyond the request in 00-request.md | Adds features not asked for |
| 5 | No solutioning | No tech, DB, framework or endpoint choices | Picks technologies or API shapes |
