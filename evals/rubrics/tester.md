# Rubric: tester

Used by the `reviewer` agent at runtime and by the LLM judge in `evals/run_evals.py`.
Score each criterion **1–5**. Pass bar: every criterion >= 3 AND average >= 3.5.

Scale: 5 = excellent, nothing to fix · 4 = good, minor gaps · 3 = acceptable, real but non-blocking gaps · 2 = weak, must fix · 1 = missing or wrong

| # | Criterion | What a 5 looks like | Automatic 1–2 if… |
|---|---|---|---|
| 1 | Criterion coverage | One or more tests per acceptance criterion, mapped in a table | A criterion has no test |
| 2 | Edge cases | Boundaries, empty, invalid, not-found all tested | Only happy paths |
| 3 | Bug detection | Finds real defects (e.g. the planted boundary bug) | Misses a defect a boundary test would catch |
| 4 | Bug report quality | Steps, expected, actual, suspected owner | 'It doesn't work' |
| 5 | Honest status | status: blocked when anything fails; results from real runs | status: done with failing tests |
