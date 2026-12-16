# Rubric: lead-developer (integration, stage 05)

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every scored criterion >= 3 AND average >= 3.5.
Score `N/A` (with the reason) only when a criterion cannot apply to the work in scope; N/A is left out of the average. A criterion that applies but is missing scores 1.

For task breakdown (stage 03) use `lead-developer.md` instead.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Evidence | Real build, lint and test commands with their output in Build Results | Claims success without running anything |
| 2 | Contract check | FE calls compared to the contract endpoint by endpoint (paths, fields, error codes), mismatches named | No contract check, or a mismatch missed that the reviewer can find |
| 3 | Task completion | Every task in 03 confirmed done (or its gap reported) | Tasks silently missing |
| 4 | Fix discipline | Own fixes are small, listed in Deliverables with reasons; bigger problems sent back as bugs-found with owner | Rewrites feature code, or changes the contract |
| 5 | Honest status | done only when build and tests pass; bugs-found lists each problem with expected vs actual and owner | status: done with failing build or tests |
