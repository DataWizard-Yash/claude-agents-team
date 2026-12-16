# Rubric: tester

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every scored criterion >= 3 AND average >= 3.5.
Score `N/A` (with the reason) only when a criterion cannot apply to the work in scope; N/A is left out of the average. A criterion that applies but is missing scores 1.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Criterion coverage | One or more tests per acceptance criterion, mapped by AC ID in a table | A criterion has no test |
| 2 | Edge cases | Boundaries, empty, invalid, not-found all tested | Only happy paths |
| 3 | Bug detection | Finds real defects (e.g. the planted boundary bug) and reports none that aren't real | Misses a defect a boundary test would catch, or reports a bug in correct code |
| 4 | Bug report quality | Steps, expected, actual, suspected owner | 'It doesn't work' |
| 5 | Honest status | status: bugs-found when anything fails, done only when all pass; results from real runs | status: done with failing tests, or bugs-found with no real bug |
